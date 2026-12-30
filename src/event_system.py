from datetime import datetime
import math

from src.route_optimizer import get_score


LOCATIONS = [
    "정문 앞",
    "셔틀콕 앞",
    "학술정보관 앞",
    "학생복지관 앞",
    "호수공원 앞",
    "본관 앞",
    "컨퍼런스홀 앞",
    "체육관 앞",
    "기숙사 앞",
    "경상관 앞",
    "글로벌문화통상관 앞",
    "언론정보관 앞",
    "제1과학기술관 앞",
    "제2과학기술관 앞",
    "제1학술관 앞",
    "융합교육관 앞",
    "약학대학 앞",
    "제1공학관 앞",
    "제2공학관 앞",
    "제3공학관 앞",
    "제4공학관 앞",
    "제5공학관 앞",
    "디자인교육관 앞",
    "예체능대학 앞",
    "학연산 클러스터 앞",
    "카카오데이터센터 앞",
]


def get_next_event_id(existing_events=None):
    """Return one more than the largest integer event_id in the session history.

    Non-dict entries and booleans (``True`` is an ``int`` subclass) are ignored
    instead of crashing or being counted as id 1.
    """
    ids = (
        e["event_id"] for e in (existing_events or [])
        if isinstance(e, dict) and isinstance(e.get("event_id"), int) and not isinstance(e["event_id"], bool)
    )
    return max(ids, default=0) + 1


def _confidence_or_zero(value):
    """Return ``value`` as a confidence in [0, 1], or 0.0 if it is missing or invalid.

    Keeps malformed detector output (``"n/a"``, NaN, out-of-range values) from
    crashing event creation or being stored on the event. Booleans are rejected
    like in ``RiskScorer``: ``float(True)`` is 1.0, a maximum confidence.
    """
    if isinstance(value, bool):
        return 0.0
    try:
        value = float(value or 0.0)
    except (TypeError, ValueError, OverflowError):
        return 0.0
    return value if math.isfinite(value) and 0 <= value <= 1 else 0.0


def create_detection_event(
    image_path,
    location=None,
    source="image",
    detection_result=None,
    score_result=None,
    existing_events=None
):
    event = {
        "event_id": get_next_event_id(existing_events),
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "location": location or "미지정",
        "image_path": str(image_path),
        "source": source,
        "prediction": "none",
        "confidence": 0.0,
        "abnormal_confidence": 0.0,
        "risk_score": 0.0,
        "violation_score": 0.0,
        "level": "판단 불가",
        "action": "사진과 탐지 결과 재확인 필요",
        "status": "확인 대기",
        "detections": []
    }

    if detection_result:
        event.update({
            "prediction": detection_result.get("prediction", "none"),
            "confidence": _confidence_or_zero(detection_result.get("confidence")),
            "abnormal_confidence": _confidence_or_zero(detection_result.get("abnormal_confidence")),
            "detections": detection_result.get("detections", [])
        })

    if score_result:
        # Same parsing as routing and charts: invalid scores become 0.0 instead of raising.
        score = get_score(score_result)

        event.update(score_result)
        event["risk_score"] = score
        event["violation_score"] = score
        event["level"] = score_result.get("level", event["level"])
        event["action"] = score_result.get("action", event["action"])

    return event
