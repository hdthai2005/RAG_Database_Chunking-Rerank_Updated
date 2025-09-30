import argparse
import os
import logging
from qdrant_client import QdrantClient
from src.config import QDRANT_HOST, QDRANT_PORT, QDRANT_COLLECTION_NAME, BACKUP_DIR

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def find_latest_snapshot(backup_dir: str) -> str | None:
	if not os.path.isdir(backup_dir):
		logging.warning(f"Thư mục backup '{backup_dir}' không tồn tại.")
		return None

	snapshot_files = [f for f in os.listdir(backup_dir) if f.endswith('.snapshot')]
	if not snapshot_files:
		logging.warning(f"Không tìm thấy tệp snapshot nào trong '{backup_dir}'.")
		return None

	latest_snapshot = max(snapshot_files, key=lambda f: os.path.getmtime(os.path.join(backup_dir, f)))
	return os.path.join(backup_dir, latest_snapshot)


def restore_from_snapshot(snapshot_path: str):
	if not os.path.exists(snapshot_path):
		logging.error(f"Lỗi: Tệp snapshot không tồn tại tại '{snapshot_path}'")
		return

	try:
		client = QdrantClient(host=QDRANT_HOST, port=QDRANT_PORT)
		client.get_collections()
	except Exception as e:
		logging.error(f"Không thể kết nối đến Qdrant tại {QDRANT_HOST}:{QDRANT_PORT}. Lỗi: {e}")
		return

	snapshot_filename = os.path.basename(snapshot_path)

	location_in_container = f"file:///qdrant/backups/{snapshot_filename}"

	logging.info(f"Đang phục hồi collection '{QDRANT_COLLECTION_NAME}' từ snapshot '{snapshot_filename}'...")
	try:
		client.recover_snapshot(
			collection_name=QDRANT_COLLECTION_NAME,
			location=location_in_container,
			wait=True
		)
		logging.info("Phục hồi thành công.")
	except Exception as e:
		logging.error(f"Lỗi khi phục hồi snapshot: {e}")


if __name__ == "__main__":
	parser = argparse.ArgumentParser(description="Phục hồi collection Qdrant từ snapshot.")
	parser.add_argument(
		"--snapshot_path",
		type=str,
		required=False,
		help="Đường dẫn đến tệp .snapshot cần phục hồi. Nếu bỏ trống, sẽ tự động phục hồi từ snapshot mới nhất."
	)
	args = parser.parse_args()

	snapshot_to_restore = args.snapshot_path
	if not snapshot_to_restore:
		logging.info("Không có đường dẫn snapshot nào được cung cấp. Đang tìm snapshot mới nhất...")
		snapshot_to_restore = find_latest_snapshot(BACKUP_DIR)

	if snapshot_to_restore:
		restore_from_snapshot(snapshot_to_restore)
	else:
		logging.error("Không thể tiến hành phục hồi do không tìm thấy snapshot.")
