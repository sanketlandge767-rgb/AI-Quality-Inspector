# AI Quality Inspector

Flask + OpenCV prototype that flags visible surface anomalies.
**It uses rule-based (heuristic) detection, not a trained model.**

## Run (Windows PowerShell, inside this folder)
```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1   # if blocked: Set-ExecutionPolicy -Scope Process Bypass
python -m pip install -r requirements.txt
python make_samples.py
python app.py
```
Open http://127.0.0.1:5000. Charts need internet (Chart.js CDN).

## Test
Upload each file in `samples/`: `good.png` should be GOOD QUALITY; the other three DEFECTIVE.
Then check history search and filter, and download a PDF. Upload a renamed text file to see error handling.

## How it works
Product mask, then difference from a median-blurred background, then contours.
Score = anomalous area % x 250 (max 100); 50 or more is DEFECTIVE. Tune values at the top of `detector.py`.
Category is a guess from region shape.

## Limits
Needs plain, matte, evenly lit products. Text, holes, texture, glare can raise false alarms.
Soft dents and hairline cracks may be missed. Synthetic samples do not prove real-world accuracy.
Local demo only: no login.

## 2-minute presentation script
**Problem (0:00-0:25).** "Manual visual inspection is slow and tiring, and two people may judge the same part differently. Small manufacturers often can't afford industrial vision systems."

**Solution (0:25-0:45).** "AI Quality Inspector is a low-cost first check: upload a photo, get a pass or fail, see where the problem is, and keep a record."

**Technology (0:45-1:05).** "Flask backend, OpenCV and NumPy analysis, SQLite history, Chart.js dashboard. Today's detector is rule-based computer vision, not a trained CNN, so every score can be explained."

**Demo (1:05-1:40).** Upload `good.png`: "Passes." Upload `scratch.png`: "Fails, and the box shows where." Download the PDF, open the dashboard: "The defect rate updates from stored records."

**Future (1:40-2:00).** "Next: collect real images, train an anomaly model such as PatchCore on good parts, measure precision and recall, and add live camera input on the line."
