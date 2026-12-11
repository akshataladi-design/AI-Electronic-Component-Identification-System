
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
