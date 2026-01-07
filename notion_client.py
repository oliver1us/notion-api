# notion_client.py
import requests
from config import NOTION_TOKEN, NOTION_VERSION

BASE_HEADERS = {
    "Authorization": f"Bearer {NOTION_TOKEN}",
    "Notion-Version": NOTION_VERSION
}

def create_file_upload(filename, number_of_parts):
    url = "https://api.notion.com/v1/file_uploads"
    payload = {
        "mode": "multi_part",
        "number_of_parts": number_of_parts,
        "filename": filename
    }
    r = requests.post(
        url,
        headers={**BASE_HEADERS, "Content-Type": "application/json"},
        json=payload
    )
    r.raise_for_status()
    return r.json()


def send_part(upload_url, part_number, data):
    r = requests.post(
        upload_url,
        headers=BASE_HEADERS,
        files={"file": data},
        data={"part_number": str(part_number)}
    )
    r.raise_for_status()


def complete_upload(upload_id):
    url = f"https://api.notion.com/v1/file_uploads/{upload_id}/complete"
    r = requests.post(url, headers=BASE_HEADERS)
    r.raise_for_status()


def attach_file_to_page(page_id, file_upload_id):
    url = f"https://api.notion.com/v1/blocks/{page_id}/children"
    payload = {
        "children": [
            {
                "object": "block",
                "type": "file",
                "file": {
                    "type": "file_upload",
                    "file_upload": {
                        "id": file_upload_id
                    }
                }
            }
        ]
    }
    r = requests.patch(
        url,
        headers={**BASE_HEADERS, "Content-Type": "application/json"},
        json=payload
    )
    r.raise_for_status()


def attach_external_video(page_id, video_url):
    url = f"https://api.notion.com/v1/blocks/{page_id}/children"

    payload = {
        "children": [
            {
                "object": "block",
                "type": "video",
                "video": {
                    "type": "external",
                    "external": {
                        "url": video_url
                    }
                }
            }
        ]
    }

    r = requests.patch(
        url,
        headers={**BASE_HEADERS, "Content-Type": "application/json"},
        json=payload
    )
    r.raise_for_status()