from __future__ import annotations

from collections import Counter
from dataclasses import dataclass

from django.templatetags.static import static

from standalone.models import AnonymousCourseFeedbackResponse, Course


FEEDBACK_THREAD_KIND = "feedback"
FEEDBACK_THREAD_ID = "feedback"
FEEDBACK_THREAD_TITLE = "Course Feedback"
FEEDBACK_FLOW_VERSION = "course-feedback-v1"
FEEDBACK_ANONYMOUS_NOTE = "All feedback is anonymous."
FEEDBACK_ESTIMATED_DURATION_LABEL = "About 1 minute"
FEEDBACK_IDLE_PREVIEW_TEXT = "Share anonymous feedback"
FEEDBACK_COMPLETE_PREVIEW_TEXT = "Thanks for your anonymous feedback"
FEEDBACK_AVATAR_URL = static("standalone/img/course-feedback-avatar.svg")
FEEDBACK_START_TEXT = (
    "We’d love your feedback on this course. All feedback is anonymous.\n\n"
    "This takes about 1 minute.\n\n"
    "Please tell us how much you agree or disagree with the following statements."
)
FEEDBACK_COMPLETE_TEXT = "Thanks for your anonymous feedback.\n\nAll feedback is anonymous."

DEFAULT_LIKERT_OPTIONS = (
    {"value": 1, "label": "1 Strongly disagree"},
    {"value": 2, "label": "2 Disagree"},
    {"value": 3, "label": "3 Neutral"},
    {"value": 4, "label": "4 Agree"},
    {"value": 5, "label": "5 Strongly agree"},
)

OVERALL_USEFULNESS_OPTIONS = (
    {"value": 1, "label": "1 Not at all useful"},
    {"value": 2, "label": "2 Slightly useful"},
    {"value": 3, "label": "3 Moderately useful"},
    {"value": 4, "label": "4 Very useful"},
    {"value": 5, "label": "5 Extremely useful"},
)


@dataclass(frozen=True)
class FeedbackPrompt:
    key: str
    order: int
    prompt_type: str
    text: str
    optional: bool = False
    options: tuple[dict[str, object], ...] = ()


FEEDBACK_PROMPTS: tuple[FeedbackPrompt, ...] = (
    FeedbackPrompt(
        key="ease_of_access",
        order=1,
        prompt_type=AnonymousCourseFeedbackResponse.PromptType.LIKERT,
        text="It was easy to access and start using this resource.",
        options=DEFAULT_LIKERT_OPTIONS,
    ),
    FeedbackPrompt(
        key="user_interface",
        order=2,
        prompt_type=AnonymousCourseFeedbackResponse.PromptType.LIKERT,
        text="The interface was clear and easy to use.",
        options=DEFAULT_LIKERT_OPTIONS,
    ),
    FeedbackPrompt(
        key="visual_clarity",
        order=3,
        prompt_type=AnonymousCourseFeedbackResponse.PromptType.LIKERT,
        text="The resource felt visually clear and well-organised overall.",
        options=DEFAULT_LIKERT_OPTIONS,
    ),
    FeedbackPrompt(
        key="question_relevance",
        order=4,
        prompt_type=AnonymousCourseFeedbackResponse.PromptType.LIKERT,
        text="The questions were relevant to the topic being taught.",
        options=DEFAULT_LIKERT_OPTIONS,
    ),
    FeedbackPrompt(
        key="question_quality",
        order=5,
        prompt_type=AnonymousCourseFeedbackResponse.PromptType.LIKERT,
        text="The overall quality of the questions was good.",
        options=DEFAULT_LIKERT_OPTIONS,
    ),
    FeedbackPrompt(
        key="critical_thinking",
        order=6,
        prompt_type=AnonymousCourseFeedbackResponse.PromptType.LIKERT,
        text="The questions helped me think about the topic rather than just guess answers.",
        options=DEFAULT_LIKERT_OPTIONS,
    ),
    FeedbackPrompt(
        key="gai_introduction_value",
        order=7,
        prompt_type=AnonymousCourseFeedbackResponse.PromptType.LIKERT,
        text="This resource will be useful for providing an introduction to GAI to our students and staff.",
        options=DEFAULT_LIKERT_OPTIONS,
    ),
    FeedbackPrompt(
        key="recommendation_confidence",
        order=8,
        prompt_type=AnonymousCourseFeedbackResponse.PromptType.LIKERT,
        text="I would feel confident recommending this resource to someone new to GAI.",
        options=DEFAULT_LIKERT_OPTIONS,
    ),
    FeedbackPrompt(
        key="overall_usefulness",
        order=9,
        prompt_type=AnonymousCourseFeedbackResponse.PromptType.LIKERT,
        text="Overall, how useful was this resource?",
        options=OVERALL_USEFULNESS_OPTIONS,
    ),
    FeedbackPrompt(
        key="worked_well",
        order=10,
        prompt_type=AnonymousCourseFeedbackResponse.PromptType.WAQ,
        text="What worked especially well for you in this resource?",
        optional=True,
    ),
    FeedbackPrompt(
        key="improve_first",
        order=11,
        prompt_type=AnonymousCourseFeedbackResponse.PromptType.WAQ,
        text="What should we improve first?",
        optional=True,
    ),
    FeedbackPrompt(
        key="missing_from_resource",
        order=12,
        prompt_type=AnonymousCourseFeedbackResponse.PromptType.WAQ,
        text="Is there anything important about learning or introducing GAI that this resource is currently missing?",
        optional=True,
    ),
)

FEEDBACK_PROMPTS_BY_KEY = {prompt.key: prompt for prompt in FEEDBACK_PROMPTS}


def feedback_preview_text(status: str) -> str:
    return FEEDBACK_COMPLETE_PREVIEW_TEXT if status == "complete" else FEEDBACK_IDLE_PREVIEW_TEXT


def feedback_intro_message() -> dict:
    return {
        "id": "feedback-intro",
        "role": "assistant",
        "kind": "feedback_note",
        "text": FEEDBACK_START_TEXT,
        "anonymous_note": FEEDBACK_ANONYMOUS_NOTE,
    }


def feedback_completion_message() -> dict:
    return {
        "id": "feedback-complete",
        "role": "assistant",
        "kind": "feedback_completion",
        "text": FEEDBACK_COMPLETE_TEXT,
        "anonymous_note": FEEDBACK_ANONYMOUS_NOTE,
    }


def feedback_prompt_message(prompt: FeedbackPrompt) -> dict:
    payload = {
        "id": f"feedback-prompt-{prompt.order}",
        "role": "assistant",
        "kind": "feedback_prompt",
        "text": prompt.text,
        "prompt_key": prompt.key,
        "prompt_order": prompt.order,
        "prompt_type": prompt.prompt_type,
        "optional": prompt.optional,
    }
    if prompt.options:
        payload["options"] = [dict(option) for option in prompt.options]
    return payload


def feedback_response_message(
    prompt: FeedbackPrompt,
    *,
    likert_value: int | None = None,
    text_response: str = "",
    skipped: bool = False,
) -> dict:
    text = text_response.strip()
    if skipped:
        text = "Skipped"
    elif prompt.prompt_type == AnonymousCourseFeedbackResponse.PromptType.LIKERT:
        option_map = {int(option["value"]): str(option["label"]) for option in prompt.options}
        text = option_map.get(int(likert_value or 0), "")
    return {
        "id": f"feedback-response-{prompt.order}",
        "role": "user",
        "kind": "feedback_response",
        "text": text,
        "prompt_key": prompt.key,
        "prompt_order": prompt.order,
        "prompt_type": prompt.prompt_type,
        "skipped": skipped,
    }


def serialize_feedback_thread(course: Course) -> dict:
    return {
        "id": FEEDBACK_THREAD_ID,
        "thread_kind": FEEDBACK_THREAD_KIND,
        "title": FEEDBACK_THREAD_TITLE,
        "anonymous_note": FEEDBACK_ANONYMOUS_NOTE,
        "status": "idle",
        "transcript": [feedback_intro_message()],
        "estimated_duration_label": FEEDBACK_ESTIMATED_DURATION_LABEL,
        "preview_text": FEEDBACK_IDLE_PREVIEW_TEXT,
        "avatar_text": "FB",
        "avatar_url": FEEDBACK_AVATAR_URL,
        "is_square": True,
        "course_id": course.pk,
    }


def feedback_prompt_for_key(prompt_key: str) -> FeedbackPrompt:
    prompt = FEEDBACK_PROMPTS_BY_KEY.get(str(prompt_key or "").strip())
    if prompt is None:
        raise ValueError("Choose a valid feedback prompt.")
    return prompt


def next_feedback_prompt(prompt: FeedbackPrompt) -> FeedbackPrompt | None:
    next_index = prompt.order
    return FEEDBACK_PROMPTS[next_index] if 0 <= next_index < len(FEEDBACK_PROMPTS) else None


def record_feedback_response(
    course: Course,
    prompt: FeedbackPrompt,
    *,
    likert_value: int | None = None,
    text_response: str = "",
    skipped: bool = False,
) -> AnonymousCourseFeedbackResponse:
    return AnonymousCourseFeedbackResponse.objects.create(
        course=course,
        prompt_key=prompt.key,
        prompt_order=prompt.order,
        prompt_type=prompt.prompt_type,
        prompt_text_snapshot=prompt.text,
        likert_value=likert_value,
        text_response=text_response.strip(),
        skipped=skipped,
        flow_version=FEEDBACK_FLOW_VERSION,
    )


def course_feedback_summary(course: Course) -> dict:
    responses = list(
        AnonymousCourseFeedbackResponse.objects.filter(course=course).order_by("-submitted_at", "-pk")
    )
    responses_by_key = {prompt.key: [] for prompt in FEEDBACK_PROMPTS}
    for response in responses:
        responses_by_key.setdefault(response.prompt_key, []).append(response)

    started_count = len(responses_by_key.get(FEEDBACK_PROMPTS[0].key, []))
    completed_count = len(responses_by_key.get(FEEDBACK_PROMPTS[-1].key, []))
    overall_usefulness_responses = responses_by_key.get("overall_usefulness", [])
    overall_usefulness_values = [int(response.likert_value) for response in overall_usefulness_responses if response.likert_value]
    written_response_count = 0
    likert_prompt_summaries = []
    written_prompt_summaries = []

    for prompt in FEEDBACK_PROMPTS:
        prompt_responses = responses_by_key.get(prompt.key, [])
        summary = {
            "prompt": prompt,
            "response_count": len(prompt_responses),
        }
        if prompt.prompt_type == AnonymousCourseFeedbackResponse.PromptType.LIKERT:
            counts = Counter(int(response.likert_value) for response in prompt_responses if response.likert_value)
            rating_count = sum(counts.values())
            average_score = (
                sum(value * count for value, count in counts.items()) / rating_count if rating_count else None
            )
            summary["rating_count"] = rating_count
            summary["average_score"] = average_score
            summary["distribution"] = [
                {
                    "value": int(option["value"]),
                    "label": str(option["label"]),
                    "count": counts.get(int(option["value"]), 0),
                    "percent": (counts.get(int(option["value"]), 0) / rating_count * 100) if rating_count else 0,
                }
                for option in prompt.options
            ]
            likert_prompt_summaries.append(summary)
            continue

        written_responses = [
            {
                "text": str(response.text_response or "").strip(),
                "submitted_at": response.submitted_at,
            }
            for response in prompt_responses
            if not response.skipped and str(response.text_response or "").strip()
        ]
        skipped_count = sum(1 for response in prompt_responses if response.skipped)
        written_response_count += len(written_responses)
        summary["written_responses"] = written_responses
        summary["text_response_count"] = len(written_responses)
        summary["skipped_count"] = skipped_count
        written_prompt_summaries.append(summary)

    return {
        "overview": {
            "total_response_count": len(responses),
            "started_count": started_count,
            "completed_count": completed_count,
            "completion_rate": (completed_count / started_count * 100) if started_count else 0,
            "written_response_count": written_response_count,
            "overall_usefulness_average": (
                sum(overall_usefulness_values) / len(overall_usefulness_values)
                if overall_usefulness_values
                else None
            ),
            "latest_response_at": responses[0].submitted_at if responses else None,
        },
        "likert_prompt_summaries": likert_prompt_summaries,
        "written_prompt_summaries": written_prompt_summaries,
    }


def course_feedback_export_rows(course: Course) -> list[list[object]]:
    option_labels_by_prompt = {
        prompt.key: {int(option["value"]): str(option["label"]) for option in prompt.options}
        for prompt in FEEDBACK_PROMPTS
        if prompt.options
    }
    rows: list[list[object]] = []
    for response in AnonymousCourseFeedbackResponse.objects.filter(course=course).order_by("submitted_at", "pk"):
        likert_label = ""
        if response.likert_value is not None:
            likert_label = option_labels_by_prompt.get(response.prompt_key, {}).get(int(response.likert_value), "")
        rows.append(
            [
                course.title,
                response.prompt_order,
                response.prompt_key,
                response.prompt_type,
                response.prompt_text_snapshot,
                response.likert_value or "",
                likert_label,
                response.text_response,
                "yes" if response.skipped else "no",
                response.flow_version,
                response.submitted_at.isoformat(),
            ]
        )
    return rows


def start_feedback_flow(*, restart: bool = False) -> dict:
    first_prompt = FEEDBACK_PROMPTS[0]
    messages = [feedback_prompt_message(first_prompt)]
    if restart:
        messages = [feedback_intro_message(), *messages]
    return {
        "status": "in_progress",
        "reset": restart,
        "messages": messages,
        "preview_text": feedback_preview_text("in_progress"),
    }


def submit_feedback_answer(
    course: Course,
    *,
    prompt_key: str,
    likert_value: int | None = None,
    text_response: str = "",
    skipped: bool = False,
) -> dict:
    prompt = feedback_prompt_for_key(prompt_key)
    if skipped and prompt.prompt_type != AnonymousCourseFeedbackResponse.PromptType.WAQ:
        raise ValueError("Only written feedback prompts can be skipped.")
    cleaned_text = str(text_response or "").strip()
    if prompt.prompt_type == AnonymousCourseFeedbackResponse.PromptType.LIKERT:
        if likert_value is None or int(likert_value) not in {1, 2, 3, 4, 5}:
            raise ValueError("Choose a feedback rating from 1 to 5.")
        cleaned_text = ""
    elif not skipped and not cleaned_text:
        raise ValueError("Write some feedback or skip this question.")

    record_feedback_response(
        course,
        prompt,
        likert_value=int(likert_value) if likert_value is not None else None,
        text_response=cleaned_text,
        skipped=skipped,
    )

    next_prompt = next_feedback_prompt(prompt)
    messages = [
        feedback_response_message(
            prompt,
            likert_value=int(likert_value) if likert_value is not None else None,
            text_response=cleaned_text,
            skipped=skipped,
        )
    ]
    if next_prompt is None:
        messages.append(feedback_completion_message())
        return {
            "status": "complete",
            "reset": False,
            "messages": messages,
            "preview_text": feedback_preview_text("complete"),
        }
    messages.append(feedback_prompt_message(next_prompt))
    return {
        "status": "in_progress",
        "reset": False,
        "messages": messages,
        "preview_text": feedback_preview_text("in_progress"),
    }
