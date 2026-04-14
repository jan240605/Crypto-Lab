from flask import Flask, request, jsonify

app = Flask(__name__)

# ---------------- HOME ROUTE ----------------
@app.route("/")
def home():
    return jsonify({
        "message": "Cipher Server is Running",
        "available_endpoints": {
            "Affine Cipher": "/affine",
            "Vigenere Cipher": "/vigenere",
            "Playfair Cipher": "/playfair"
        }
    })

# Optional: avoid favicon 404
@app.route("/favicon.ico")
def favicon():
    return "", 204


# ---------------- AFFINE CIPHER ----------------
def mod_inverse(a, m):
    for i in range(m):
        if (a * i) % m == 1:
            return i
    return None

def affine_encrypt(text, a, b):
    result = ""
    for char in text.upper():
        if char.isalpha():
            x = ord(char) - 65
            result += chr((a * x + b) % 26 + 65)
    return result


# ---------------- VIGENERE CIPHER ----------------
def vigenere_encrypt(text, key):
    result = ""
    key = key.upper()
    j = 0

    for char in text.upper():
        if char.isalpha():
            p = ord(char) - 65
            k = ord(key[j % len(key)]) - 65
            result += chr((p + k) % 26 + 65)
            j += 1
    return result


# ---------------- PLAYFAIR CIPHER ----------------
def generate_matrix(key):
    key = key.replace("J", "I").upper()
    matrix = []

    for c in key:
        if c.isalpha() and c not in matrix:
            matrix.append(c)

    for c in "ABCDEFGHIKLMNOPQRSTUVWXYZ":
        if c not in matrix:
            matrix.append(c)

    return [matrix[i:i + 5] for i in range(0, 25, 5)]

def find_pos(matrix, ch):
    for i in range(5):
        for j in range(5):
            if matrix[i][j] == ch:
                return i, j

def playfair_encrypt(text, key):
    matrix = generate_matrix(key)
    text = text.replace("J", "I").upper()

    i = 0
    result = ""

    while i < len(text):
        a = text[i]
        b = text[i + 1] if i + 1 < len(text) else 'X'

        if a == b:
            b = 'X'
            i += 1
        else:
            i += 2

        r1, c1 = find_pos(matrix, a)
        r2, c2 = find_pos(matrix, b)

        if r1 == r2:
            result += matrix[r1][(c1 + 1) % 5]
            result += matrix[r2][(c2 + 1) % 5]
        elif c1 == c2:
            result += matrix[(r1 + 1) % 5][c1]
            result += matrix[(r2 + 1) % 5][c2]
        else:
            result += matrix[r1][c2]
            result += matrix[r2][c1]

    return result


# ---------------- API ROUTES ----------------
@app.route("/affine", methods=["POST"])
def affine():
    data = request.json
    cipher = affine_encrypt(data["text"], data["a"], data["b"])
    return jsonify({"ciphertext": cipher})

@app.route("/vigenere", methods=["POST"])
def vigenere():
    data = request.json
    cipher = vigenere_encrypt(data["text"], data["key"])
    return jsonify({"ciphertext": cipher})

@app.route("/playfair", methods=["POST"])
def playfair():
    data = request.json
    cipher = playfair_encrypt(data["text"], data["key"])
    return jsonify({"ciphertext": cipher})


# ---------------- MAIN ----------------
if __name__ == "__main__":
    app.run(debug=True)
