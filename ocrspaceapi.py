import requests

def extract_resume_text(file_path):
    URL = "https://api.ocr.space/parse/image"
    OCRSPACE_APY_KEY = os.getenv("OCRSPACE_API_KEY")

    with open(file_path, "rb") as resume:
        response = requests.post(
            URL,
            headers= {"apikey" : OCRSPACE_APY_KEY},
            files = {"file": resume},
            data = {"language": "eng"}
        )

    data = response.json()
    resume_data = data["ParsedResults"][0]["ParsedText"]

    return resume_data