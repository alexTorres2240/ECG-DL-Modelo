import base64

with open("subject_3.jpg", "rb") as image_file:
    encoded = base64.b64encode(image_file.read())
    print(encoded.decode())
