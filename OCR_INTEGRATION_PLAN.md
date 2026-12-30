# Fine-Tuned Small-Text OCR Integration Plan

Integration plan and improvements for replacing stock EasyOCR in [app.py](file:///c:/Users/KAVIN/Downloads/Cyberbullying_Detection/app.py) with the fine-tuned `ui_small_text` recognizer, tuned CRAFT detection parameters, tiled inference with NMS, and word-to-line grouping—while keeping `/api/ocr-analyze` and all existing pages unchanged.

---

## 1. Bundle OCR Model Weights & Network Definition (Tracked in Git)
Make the project self-contained instead of relying on `~/.EasyOCR/user_network`:

- Create `models/ocr/` and `models/ocr/user_network/`.
- Copy model weights from `ocr_finetuning`:
  - `C:\Users\KAVIN\Downloads\ocr_finetuning\custom_models\ui_small_text.pth` → `models/ocr/ui_small_text.pth` (~15 MB)
  - `C:\Users\KAVIN\Downloads\ocr_finetuning\custom_models\craft_mlt_25k.pth` → `models/ocr/craft_mlt_25k.pth` (~83 MB)
- Copy custom recognizer architecture and config:
  - `C:\Users\KAVIN\.EasyOCR\user_network\ui_small_text.py` → `models/ocr/user_network/ui_small_text.py`
  - `C:\Users\KAVIN\.EasyOCR\user_network\ui_small_text.yaml` → `models/ocr/user_network/ui_small_text.yaml`
- **Keep `*.pth` tracked in Git** (do not add to `.gitignore`) so anyone cloning the repository gets the weights out of the box. *(Note: `craft_mlt_25k.pth` is ~83 MB, which is under GitHub's 100 MB limit but will show a >50 MB warning on push unless Git LFS is used.)*

---

## 2. Create Reusable OCR Module (`ocr_pipeline.py`)
Adapt the inference pipeline from `C:\Users\KAVIN\Downloads\ocr_finetuning\scripts\infer_easyocr.py` with the following improvements:

### A. Safe Image Decoding (Pillow → BGR)
Instead of raw `cv2.imdecode(..., cv2.IMREAD_COLOR)`—which ignores EXIF rotation and turns transparent RGBA PNGs black:
- Decode `image_bytes` with `PIL.Image.open(io.BytesIO(image_bytes))`.
- Apply `PIL.ImageOps.exif_transpose(img)` so mobile screenshots/photos are oriented properly.
- If the image has an alpha channel (`RGBA` / `LA` / `P` with transparency), composite it onto a white (`255, 255, 255`) background.
- Convert RGB → BGR NumPy array for EasyOCR/OpenCV, raising a clear `ValueError` on corrupt/unreadable images.

### B. Lazy `easyocr.Reader` Initialization + Fallback Fix
- Support `USE_CUSTOM_OCR=1` (default) to use `ui_small_text`:
  - `lang_list=["en"]`, `gpu=False` (or env-configurable)
  - `recog_network="ui_small_text"`
  - `model_storage_directory=OCR_MODEL_DIR` (`models/ocr`)
  - `user_network_directory=OCR_USER_NET_DIR` (`models/ocr/user_network`)
  - `download_enabled=False`
- When `USE_CUSTOM_OCR=0` (stock EasyOCR fallback), set `download_enabled=True` so stock EasyOCR does not fail if `english_g2.pth` is not bundled in `models/ocr/`.

### C. Tuned Detection & CPU-Friendly Tiling
- Use the small-text tuned `readtext` kwargs:
  - `mag_ratio=2.0`, `canvas_size=2560`, `min_size=8`, `low_text=0.3`, `text_threshold=0.6`, `link_threshold=0.4`, `width_ths=0.1`
- **Tiling threshold:** Only tile when `max(h, w) > 1280` (configurable via `OCR_TILE_SIZE`, default `1280`, `tile_overlap=0.2`) so normal screenshots run in a single pass without unnecessary CPU latency.

### D. Improved NMS for Tile Boundaries (IoU + IoA)
- Plain IoU (`iou > 0.4`) can miss partial words cut in half at a tile edge.
- In `nms_results`, suppress a box if **either**:
  - `iou(box_a, box_b) > 0.4`, **or**
  - intersection-over-smaller-area `inter / min(area_a, area_b) > 0.65`.

### E. Filtering & Line Grouping
- Filter out low-confidence noise (`min_conf=0.25`) and group words into ordered lines (`y_tol_ratio=0.35`).
- Expose `extract_text_from_bytes(image_bytes: bytes) -> list[str]`.

---

## 3. Wire `ocr_pipeline.py` into `app.py`
Update [app.py](file:///c:/Users/KAVIN/Downloads/Cyberbullying_Detection/app.py):
- Remove the inline `get_ocr_reader()` stock initialization and import `extract_text_from_bytes` from `ocr_pipeline`.
- In `api_ocr_analyze()` (`/api/ocr-analyze`):
  - Call `extracted_lines = extract_text_from_bytes(image_bytes)`.
  - Join lines with `"\n".join(extracted_lines)` so the editable textarea in [image_analysis.html](file:///c:/Users/KAVIN/Downloads/Cyberbullying_Detection/templates/image_analysis.html) displays clean line breaks (`preprocess()` normalizes whitespace automatically).
  - Keep all JSON response keys intact (`flagged`, `label`, `category`, `category_display`, `confidence`, `scores`, `segments`, `key_terms`, `cleaned`, `extracted_text`, `lines`) so [app.js](file:///c:/Users/KAVIN/Downloads/Cyberbullying_Detection/static/app.js) works without changes.

---

## 4. Update Dependencies (`requirements.txt`)
Add the image/OpenCV dependencies alongside `easyocr` in [requirements.txt](file:///c:/Users/KAVIN/Downloads/Cyberbullying_Detection/requirements.txt):
- `opencv-python-headless>=4.8.0`
- `pillow`

---

## 5. Verification & Testing (`tests/test_app.py`)
Keep default unit tests fast while still verifying the OCR endpoint:
- **Fast unit tests (always run):**
  - `POST /api/ocr-analyze` with missing file, empty file, and unsupported extension → `400`.
  - `POST /api/ocr-analyze` with mocked `extract_text_from_bytes` returning sample cyberbullying lines → `200` and expected JSON fields.
- **Real OCR integration test (opt-in):**
  - Gate real `ui_small_text` + `craft_mlt_25k` inference on [sample/ss.png](file:///c:/Users/KAVIN/Downloads/Cyberbullying_Detection/sample/ss.png) behind `@unittest.skipUnless(os.getenv("RUN_OCR_TESTS") == "1", ...)` so normal `unittest` runs stay sub-second.
- **Manual UI check:**
  - Run `python app.py`, open `/image-analysis`, upload `sample/ss.png`, and verify extracted line formatting, verdict, and word-weight highlighting.
