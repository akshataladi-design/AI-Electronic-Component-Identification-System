import os
import json
import sqlite3
import uuid

import numpy as np
import tensorflow as tf

from PIL import Image
from flask import Flask, render_template, request, redirect, url_for


# -----------------------------------
# 1. FLASK CONFIGURATION
# -----------------------------------

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

MODEL_PATH = os.path.join(
    BASE_DIR, "model", "electronic_component_model_v2.keras"
)

CLASS_PATH = os.path.join(
    BASE_DIR, "model", "class_names_v2.json"
)

UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")

DATABASE = os.path.join(BASE_DIR, "predictions.db")

IMAGE_SIZE = (180, 180)

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# -----------------------------------
# 2. LOAD TRAINED MODEL
# -----------------------------------

model = tf.keras.models.load_model(MODEL_PATH)

with open(CLASS_PATH, "r") as file:
    class_names = json.load(file)


# -----------------------------------
# 3. COMPONENT INFORMATION
# -----------------------------------

component_details = {

    "resistor": {
        "description": "A passive electronic component that opposes the flow of electric current.",
        "uses": "Limits current, divides voltage and protects sensitive electronic components.",
        "applications": "LED circuits, power supplies, amplifiers and electronic control boards.",
        "working": "Produces a voltage drop when current flows through it according to Ohm's law.",
        "symbol": "──/\\/\\/──"
    },

    "capacitor": {
        "description": "A passive component that stores electrical energy in an electric field.",
        "uses": "Stores charge, filters signals and smooths voltage fluctuations.",
        "applications": "Power supply filters, audio circuits, timing circuits and electronic devices.",
        "working": "Stores electrical charge between two conductive plates separated by a dielectric.",
        "symbol": "──| |──"
    },

    "diode": {
        "description": "A semiconductor component that mainly allows current to flow in one direction.",
        "uses": "Rectification, reverse-polarity protection and signal detection.",
        "applications": "AC-to-DC converters, battery chargers and protection circuits.",
        "working": "Its PN junction conducts in forward bias and blocks most current in reverse bias.",
        "symbol": "──|>|──"
    },

    "led": {
        "description": "A light-emitting diode that produces light when forward biased.",
        "uses": "Indicates operating status and produces visible light.",
        "applications": "Indicator lamps, digital displays, lighting and electronic panels.",
        "working": "Electrons and holes recombine in the semiconductor and release energy as light.",
        "symbol": "──|>|── ↗ ↗"
    },

    "transistor": {
        "description": "A semiconductor device used for electronic switching and amplification.",
        "uses": "Controls current and amplifies electrical signals.",
        "applications": "Audio amplifiers, digital circuits, motor drivers and switching power supplies.",
        "working": "A control signal regulates current through the transistor.",
        "symbol": "BJT / MOSFET transistor symbol"
    },

    "ic": {
        "description": "An integrated circuit contains many electronic components fabricated on a single semiconductor chip.",
        "uses": "Performs processing, control, amplification and signal operations.",
        "applications": "Computers, smartphones, communication systems and embedded devices.",
        "working": "Multiple miniaturized semiconductor devices work together on one chip.",
        "symbol": "──[ IC ]──"
    },

    "buck_converter": {
        "description": "A DC-DC switching converter that reduces input DC voltage.",
        "uses": "Steps down DC voltage and provides regulated power.",
        "applications": "Battery-powered devices, embedded systems and power supply circuits.",
        "working": "Uses switching and energy-storage components to regulate a lower output voltage.",
        "symbol": "[ DC-DC Buck Converter ]"
    },

    "potentiometer": {
        "description": "A variable resistor with an adjustable contact called a wiper.",
        "uses": "Adjusts resistance and output voltage.",
        "applications": "Volume controls, calibration circuits and adjustable voltage dividers.",
        "working": "Moving the wiper changes the resistance ratio between its terminals.",
        "symbol": "──/\\/\\/── ↗"
    },

    "push_switch": {
        "description": "A manually operated switch activated by pressing a button.",
        "uses": "Opens or closes an electrical circuit manually.",
        "applications": "Reset buttons, doorbells, keyboards and control panels.",
        "working": "Pressing the button changes the electrical contact state.",
        "symbol": "──o  o──"
    },

    "rocker_switch": {
        "description": "A mechanical switch operated by rocking its actuator.",
        "uses": "Turns electrical equipment ON and OFF.",
        "applications": "Home appliances, power strips and electronic equipment.",
        "working": "Rocking the actuator moves internal contacts to open or close the circuit.",
        "symbol": "──o/  o──"
    },

    "relay": {
        "description": "An electrically operated switch that uses an electromagnetic coil.",
        "uses": "Switches circuits and provides electrical isolation.",
        "applications": "Industrial automation, motor control and protection systems.",
        "working": "An energized coil creates a magnetic field that moves electrical contacts.",
        "symbol": "[ Coil ] ──o/ o──"
    },

    "buzzer": {
        "description": "An electronic component that produces an audible sound.",
        "uses": "Generates warning sounds and audio alerts.",
        "applications": "Alarms, security systems, timers and electronic devices.",
        "working": "Converts electrical energy into sound using a vibrating element or oscillator.",
        "symbol": "──( BUZZER )──"
    },

    "seven_segment": {
        "description": "A display containing seven individual segments used to display numerical digits.",
        "uses": "Displays numbers and some characters.",
        "applications": "Digital clocks, counters, calculators and digital meters.",
        "working": "Selected segments are switched ON and OFF to form numerical digits.",
        "symbol": "[ 7-SEG DISPLAY ]"
    },

    "lcd": {
        "description": "A liquid crystal display used to show text and information.",
        "uses": "Displays characters, numbers and system information.",
        "applications": "Embedded systems, digital meters and electronic control panels.",
        "working": "Electric fields control liquid crystal orientation to regulate light transmission.",
        "symbol": "[ LCD ]"
    },

    "inductor": {
        "description": "A passive component that stores energy in a magnetic field.",
        "uses": "Stores magnetic energy and opposes changes in current.",
        "applications": "Filters, switching power supplies, DC-DC converters and oscillators.",
        "working": "Current through its coil creates a magnetic field and changing current induces an opposing voltage.",
        "symbol": "──((((──"
    }
}


# -----------------------------------
# 4. GET COMPONENT DETAILS
# -----------------------------------

def get_details(component):

    key = component.lower().strip().replace(" ", "_").replace("-", "_")

    return component_details.get(key, {
        "description": "Information not available.",
        "uses": "Refer to the component datasheet.",
        "applications": "Electronic circuits and devices.",
        "working": "Depends on the component type.",
        "symbol": "Circuit symbol not available."
    })


# -----------------------------------
# 5. DATABASE
# -----------------------------------

def init_database():

    connection = sqlite3.connect(DATABASE)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            component TEXT,
            confidence REAL,
            image_path TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()
    connection.close()


init_database()


# -----------------------------------
# 6. DASHBOARD STATISTICS
# -----------------------------------

def get_dashboard_data():

    connection = sqlite3.connect(DATABASE)

    total_predictions = connection.execute(
        "SELECT COUNT(*) FROM predictions"
    ).fetchone()[0]

    connection.close()

    return {
        "total_components": len(component_details),
        "total_predictions": total_predictions,
        "supported_classes": len(class_names),
        "model_accuracy": "Not measured"
    }


# -----------------------------------
# 7. IMAGE PREDICTION
# -----------------------------------

def predict_component(image_path):

    image = Image.open(image_path).convert("RGB")

    image = image.resize(IMAGE_SIZE)

    image_array = np.array(image, dtype=np.float32)

    image_array = np.expand_dims(image_array, axis=0)

    predictions = model.predict(image_array, verbose=0)[0]

    predicted_index = int(np.argmax(predictions))

    component = class_names[predicted_index]

    confidence = float(predictions[predicted_index]) * 100

    return component, round(confidence, 2)


# -----------------------------------
# 8. HOME PAGE
# -----------------------------------

@app.route("/")
def home():

    dashboard = get_dashboard_data()

    return render_template(
        "index.html",
        **dashboard
    )


# -----------------------------------
# 9. PREDICT COMPONENT
# -----------------------------------

@app.route("/predict", methods=["POST"])
def predict():

    if "file" not in request.files:
        return render_template(
            "index.html",
            error="Please upload an image.",
            **get_dashboard_data()
        )

    file = request.files["file"]

    if file.filename == "":
        return render_template(
            "index.html",
            error="No image selected.",
            **get_dashboard_data()
        )

    try:

        image = Image.open(file.stream).convert("RGB")

        filename = str(uuid.uuid4()) + ".jpg"

        image_path = os.path.join(UPLOAD_FOLDER, filename)

        image.save(image_path)

        prediction, confidence = predict_component(image_path)

        details = get_details(prediction)

        relative_image_path = "uploads/" + filename

        connection = sqlite3.connect(DATABASE)

        connection.execute(
            """
            INSERT INTO predictions
            (component, confidence, image_path)
            VALUES (?, ?, ?)
            """,
            (prediction, confidence, relative_image_path)
        )

        connection.commit()
        connection.close()

        return render_template(
            "index.html",

            prediction=prediction,
            confidence=confidence,
            image_path=relative_image_path,

            description=details["description"],
            uses=details["uses"],
            applications=details["applications"],
            working=details["working"],
            circuit_symbol=details["symbol"],

            **get_dashboard_data()
        )

    except Exception as error:

        return render_template(
            "index.html",
            error="Prediction failed: " + str(error),
            **get_dashboard_data()
        )


# -----------------------------------
# 10. PREDICTION HISTORY
# -----------------------------------

@app.route("/history")
def history():

    connection = sqlite3.connect(DATABASE)

    connection.row_factory = sqlite3.Row

    records = connection.execute(
        "SELECT * FROM predictions ORDER BY id DESC"
    ).fetchall()

    connection.close()

    return render_template(
        "history.html",
        records=records
    )


# -----------------------------------
# 11. RUN APPLICATION
# -----------------------------------

if __name__ == "__main__":

    app.run(debug=True)
