import pytest

from src.detector import Detector


@pytest.mark.parametrize("threshold", [0, -0.1, 1.1, float("nan"), float("inf"), None, "high"])
def test_invalid_prediction_threshold_is_rejected_before_loading_model(tmp_path, threshold):
    # The model path does not exist, so reaching the loader would raise FileNotFoundError.
    with pytest.raises(ValueError, match="prediction_threshold"):
        Detector(model_path=tmp_path / "missing.pt", prediction_threshold=threshold)


@pytest.mark.parametrize("threshold", [0.5, 1, "0.25"])
def test_valid_prediction_threshold_reaches_model_check(tmp_path, threshold):
    with pytest.raises(FileNotFoundError, match="Model file not found"):
        Detector(model_path=tmp_path / "missing.pt", prediction_threshold=threshold)


def test_model_path_pointing_to_a_directory_is_rejected(tmp_path):
    with pytest.raises(FileNotFoundError, match="Model file not found"):
        Detector(model_path=tmp_path)


def test_image_path_pointing_to_a_directory_is_rejected_before_inference(tmp_path):
    detector = Detector.__new__(Detector)

    class FailingModel:
        def __call__(self, *args, **kwargs):
            raise AssertionError("model must not run on a directory")

    detector.model = FailingModel()
    with pytest.raises(FileNotFoundError, match="Image file not found"):
        detector.predict(tmp_path)
