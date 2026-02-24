from typing import Optional


def extract_video_id(url: str) -> Optional[str]:
    if not isinstance(url, str):
        return None

    if "v=" in url:
        try:
            return url.split("v=")[1].split("&")[0]
        except:
            return None

    elif "youtu.be/" in url:
        try:
            return url.split("youtu.be/")[1].split("?")[0]
        except:
            return None

    elif "youtube.com/shorts/" in url:
        try:
            return url.split("youtube.com/shorts/")[1].split("?")[0]
        except:
            return None

    return None


def clean_channel_name(name: str) -> str:
    return (
        "".join(c for c in name if c.isalnum() or c in (" ", "-", "_"))
        .strip()
        .replace(" ", "_")
    )
