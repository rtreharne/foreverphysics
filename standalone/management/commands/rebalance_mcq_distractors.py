import json
from pathlib import Path

from django.core.management.base import BaseCommand
from django.db import transaction

from standalone.models import QuestionBankItem
from standalone.services.questions import (
    _single_answer_unique_longest_signal_error,
    regenerate_single_answer_distractors,
)


class Command(BaseCommand):
    help = "Rebalance distractors for stored practice MCQs whose correct answer is the uniquely longest option."

    def add_arguments(self, parser):
        parser.add_argument(
            "--course-id",
            type=int,
            help="Limit the rebalance to one course ID.",
        )
        parser.add_argument(
            "--limit",
            type=int,
            default=0,
            help="Maximum number of practice MCQs to process. 0 means no limit.",
        )
        parser.add_argument(
            "--apply",
            action="store_true",
            help="Apply the distractor updates. Without this flag the command only reports what would change.",
        )
        parser.add_argument(
            "--output",
            type=str,
            default="",
            help="Optional path to write a JSON report.",
        )

    def handle(self, *args, **options):
        queryset = (
            QuestionBankItem.objects.filter(
                bank_type=QuestionBankItem.BankType.PRACTICE,
                status=QuestionBankItem.Status.APPROVED,
                question_type=QuestionBankItem.QuestionType.MCQ,
                is_numerical=False,
                is_coding_question=False,
            )
            .select_related("course", "block", "learning_objective", "linked_question", "source_chunk")
            .order_by("course_id", "block__order", "pk")
        )
        course_id = options.get("course_id")
        if course_id:
            queryset = queryset.filter(course_id=course_id)

        targets: list[tuple[QuestionBankItem, str]] = []
        for question in queryset:
            issue = _single_answer_unique_longest_signal_error(
                str(question.correct_answer or "").strip(),
                [str(distractor or "").strip() for distractor in (question.distractors or []) if str(distractor or "").strip()],
            )
            if issue:
                targets.append((question, issue))

        limit = max(0, int(options.get("limit") or 0))
        if limit:
            targets = targets[:limit]

        apply_changes = bool(options.get("apply"))
        processed_rows: list[dict] = []
        updated_rows: list[dict] = []
        failures: list[dict] = []
        updated_question_ids: list[int] = []

        for question, issue in targets:
            row = {
                "practice_question_id": question.pk,
                "validation_question_id": question.linked_question_id,
                "course_id": question.course_id,
                "course_title": question.course.title,
                "block_id": question.block_id,
                "block_title": question.block.title if question.block_id else "",
                "learning_objective_id": question.learning_objective_id,
                "issue": issue,
                "stem": question.stem,
                "correct_answer": question.correct_answer,
                "old_distractors": list(question.distractors or []),
            }
            processed_rows.append(row)
            if not apply_changes:
                continue

            try:
                new_distractors = regenerate_single_answer_distractors(question)
                with transaction.atomic():
                    question.distractors = list(new_distractors)
                    question.save(update_fields=["distractors", "updated_at"])
                    updated_question_ids.append(question.pk)
                    linked_question = question.linked_question
                    if linked_question and linked_question.question_type == QuestionBankItem.QuestionType.MCQ:
                        linked_question.distractors = list(new_distractors)
                        linked_question.save(update_fields=["distractors", "updated_at"])
                        updated_question_ids.append(linked_question.pk)
                updated_rows.append(
                    {
                        **row,
                        "new_distractors": list(new_distractors),
                    }
                )
            except Exception as exc:
                failures.append(
                    {
                        **row,
                        "error": str(exc),
                    }
                )

        summary = {
            "course_id": course_id,
            "apply": apply_changes,
            "target_count": len(targets),
            "updated_pair_count": len(updated_rows),
            "updated_question_count": len(updated_question_ids),
            "updated_question_ids": updated_question_ids,
            "failure_count": len(failures),
            "processed_rows": processed_rows,
            "updated_rows": updated_rows,
            "failures": failures,
        }

        output_text = json.dumps(summary, indent=2, ensure_ascii=False)
        output_path = str(options.get("output") or "").strip()
        if output_path:
            path = Path(output_path)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(output_text + ("\n" if not output_text.endswith("\n") else ""), encoding="utf-8")
            self.stdout.write(self.style.SUCCESS(f"Wrote report to {path}"))

        if apply_changes:
            self.stdout.write(
                self.style.SUCCESS(
                    f"Processed {len(targets)} biased practice MCQ(s), updated {len(updated_rows)} pair(s), failures={len(failures)}."
                )
            )
        else:
            self.stdout.write(
                self.style.WARNING(
                    f"Dry run only. {len(targets)} biased practice MCQ(s) would be rebalanced."
                )
            )

        self.stdout.write(output_text)
