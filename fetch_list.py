import json
import urllib.request
import urllib.parse
import ssl

# ==========================================
# 設定
# ==========================================
API_KEY = 'XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX'
HANDLE = '@Nemo_Suzumi'
OUTPUT_FILE = 'list.json'
# ==========================================

def get_channel_uploads_playlist_id(api_key, handle):
    """ハンドル名からチャンネルの全動画（Uploads）プレイリストのIDを取得"""
    safe_handle = urllib.parse.quote(handle)
    url = f"https://www.googleapis.com/youtube/v3/channels?part=contentDetails&forHandle={safe_handle}&key={api_key}"

    req = urllib.request.Request(url)
    context = ssl.create_default_context()
    with urllib.request.urlopen(req, context=context) as res:
        data = json.loads(res.read())
        if 'items' not in data or len(data['items']) == 0:
            raise Exception(f"チャンネル {handle} が見つかりませんでした。")

        return data['items'][0]['contentDetails']['relatedPlaylists']['uploads']

def get_all_playlist_videos(api_key, playlist_id):
    """プレイリスト内の動画をページネーションで全件取得"""
    videos = []
    page_token = ""

    while True:
        url = f"https://www.googleapis.com/youtube/v3/playlistItems?part=snippet&maxResults=50&playlistId={playlist_id}&key={api_key}"
        if page_token:
            url += f"&pageToken={page_token}"

        req = urllib.request.Request(url)
        context = ssl.create_default_context()
        with urllib.request.urlopen(req, context=context) as res:
            data = json.loads(res.read())

            for item in data['items']:
                snippet = item['snippet']
                videos.append({
                    "publishedAt": snippet['publishedAt'],
                    "title": snippet['title'],
                    "videoId": snippet['resourceId']['videoId']
                })

            page_token = data.get('nextPageToken')
            print(f"取得中... 現在 {len(videos)} 件")

            if not page_token:
                break

    return videos

def main():
    if API_KEY == 'YOUR_API_KEY_HERE':
        print("エラー: スクリプト内の API_KEY を設定してください。")
        return

    try:
        print(f"【{HANDLE}】 の情報を取得しています...")
        uploads_id = get_channel_uploads_playlist_id(API_KEY, HANDLE)

        videos = get_all_playlist_videos(API_KEY, uploads_id)

        # 念のため公開日時の降順（新しい順）でソート
        videos.sort(key=lambda x: x['publishedAt'], reverse=True)

        with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
            json.dump(videos, f, ensure_ascii=False, indent=2)

        print(f"\n完了: 合計 {len(videos)} 件の動画データを {OUTPUT_FILE} に保存しました。")

    except Exception as e:
        print(f"エラーが発生しました: {e}")

if __name__ == '__main__':
    main()
