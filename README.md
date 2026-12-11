# AI-Based Electronic Component Identification System

A software-only academic prototype using Python, Flask, TensorFlow/Keras CNN, OpenCV-ready image workflow, and SQLite history.

## What it does
- Upload a component image (JPG, PNG, JPEG, WEBP).
- A CNN predicts one category learned from your dataset.
- Displays a confidence score and basic educational information.
- Saves predictions in SQLite and shows recent history.

## Important limitation
The model identifies the **category** represented in its training data. It does not reliably determine an exact manufacturer/part number, electrical rating, resistor value, diode polarity, or transistor pinout. Those require separate validated techniques and reference data. Never use the prediction as the only basis for wiring or powering a circuit.

## 1. Install Python
Use Python 3.10 or 3.11 (64-bit) for a straightforward TensorFlow setup. During installation, select **Add Python to PATH**.

## 2. Open the project in VS Code
Extract the ZIP, open the `Electronic_Component_AI` folder in VS Code, then open Terminal > New Terminal.

## 3. Create and activate a virtual environment (Windows PowerShell)
```powershell
py -3.10 -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```
If PowerShell blocks activation, run this once in that terminal:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

## 4. Prepare the image dataset
Create this folder structure. Folder names are the class labels; use lowercase names consistently.

```text
dataset/
  train/
    capacitor/
    diode/
    ic/
    led/
    resistor/
    transistor/
  validation/
    capacitor/
    diode/
    ic/
    led/
    resistor/
    transistor/
```

Put images of each component inside its matching folder. A practical starting target is 100–300 varied images per class for training and 20–60 separate images per class for validation. These are targets, not guarantees. Use different backgrounds, orientations, lighting and component examples. Do not put the same photo in both training and validation. Use images you have permission to use.

For a first test, you can start with fewer classes (for example resistor, capacitor and diode), but the folder names must exist in both train and validation. The training script discovers the class folders automatically.

## 5. Train the AI model
With the virtual environment active:
```powershell
python train_model.py
```
Training may take time and requires an internet connection only if dependencies need downloading. The trained model is saved as `model/component_model.keras`.

If training runs out of memory, reduce `BATCH_SIZE` in `train_model.py` from 32 to 8 or 16.

## 6. Run the website
```powershell
python app.py
```
Open this address in Chrome:
`http://127.0.0.1:5000`

Upload a clear image. Use the History link to view previous predictions.

## 7. Troubleshooting
- **Model not trained:** run `python train_model.py` and confirm the `.keras` file exists in `model`.
- **Module not found:** activate `venv`, then run `pip install -r requirements.txt`.
- **Class mismatch:** do not rename or add dataset class folders after training; retrain the model if classes change.
- **Poor predictions:** improve dataset quality and class balance; test on new photos not used during training.
- **TensorFlow installation error:** confirm Python is 64-bit Python 3.10/3.11 and install packages inside the virtual environment.

## Suggested future improvements
1. Add a top-3 prediction list and an uncertainty threshold.
2. Add resistor colour-band detection using OpenCV.
3. Add OCR to read markings on ICs.
4. Add a verified component datasheet database.
5. Add separate models/datasets for package, polarity and pin identification.

## Project flow
Image upload -> preprocessing -> CNN classification -> prediction + confidence -> component information -> SQLite history.
