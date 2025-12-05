from dotenv import load_dotenv
load_dotenv()  # <--- load environment variables from .env

from app import create_app

app = create_app()

if __name__ == "__main__":
    # host='0.0.0.0' lets ngrok reach it
    # port=5000 matches your ngrok command
    app.run(debug=True, host="0.0.0.0", port=5000)
