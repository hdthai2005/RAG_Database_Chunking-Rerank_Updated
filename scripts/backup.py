import os
import requests
import logging
from datetime import datetime
from qdrant_client import QdrantClient
from src.config import QDRANT_HOST, QDRANT_PORT, QDRANT_COLLECTION_NAME, BACKUP_DIR

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')


def create_and_download_snapshot():
	try:
		client = QdrantClient(host=QDRANT_HOST, port=QDRANT_PORT)
		client.get_collections()  # Kiểm tra kết nối
	except Exception as e:
		logging.error(f"Không thể kết nối đến Qdrant tại {QDRANT_HOST}:{QDRANT_PORT}. Lỗi: {e}")
		return

	logging.info(f"Đang tạo snapshot cho collection '{QDRANT_COLLECTION_NAME}'...")
	try:
		snapshot_info = client.create_snapshot(
			collection_name=QDRANT_COLLECTION_NAME,
			wait=True
		)
		snapshot_name = snapshot_info.name
		logging.info(f"Đã tạo thành công snapshot: {snapshot_name}")
	except Exception as e:
		logging.error(f"Lỗi khi tạo snapshot: {e}")
		return

	snapshot_url = f"http://{QDRANT_HOST}:{QDRANT_PORT}/collections/{QDRANT_COLLECTION_NAME}/snapshots/{snapshot_name}"

	os.makedirs(BACKUP_DIR, exist_ok=True)

	timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
	local_filename = f"{os.path.splitext(snapshot_name)[0]}_{timestamp}{os.path.splitext(snapshot_name)[1]}"
	local_snapshot_path = os.path.join(BACKUP_DIR, local_filename)

	logging.info(f"Đang tải snapshot từ {snapshot_url}...")
	try:
		with requests.get(snapshot_url, stream=True) as r:
			r.raise_for_status()
			with open(local_snapshot_path, "wb") as f:
				for chunk in r.iter_content(chunk_size=8192):
					f.write(chunk)
		logging.info(f"Đã lưu snapshot vào: {local_snapshot_path}")
	except requests.exceptions.RequestException as e:
		logging.error(f"Lỗi khi tải snapshot: {e}")
		if os.path.exists(local_snapshot_path):
			os.remove(local_snapshot_path)
			logging.info(f"Đã xóa tệp snapshot không hoàn chỉnh: {local_snapshot_path}")


if __name__ == "__main__":
	create_and_download_snapshot()
