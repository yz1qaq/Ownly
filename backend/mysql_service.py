from datetime import date, datetime
from decimal import Decimal
import hashlib
import logging
import secrets

import pymysql
from pymysql.cursors import DictCursor

from config import MYSQL_CONFIG


logger = logging.getLogger("ownly.mysql")


HALL_DEFINITIONS = [
    {
        "code": "life",
        "name": "生活馆",
        "sort_order": 10,
        "spaces": [
            ("wardrobe", "衣橱间", 10),
            ("shoes", "鞋墙", 20),
            ("beauty", "美妆台", 30),
            ("daily", "日用柜", 40),
            ("sports", "运动角", 50),
            ("other", "其他", 999),
        ],
    },
    {
        "code": "digital",
        "name": "数码馆",
        "sort_order": 20,
        "spaces": [
            ("electronics", "电子产品", 10),
            ("game_storage", "游戏存储", 20),
            ("other", "其他", 999),
        ],
    },
    {
        "code": "collection",
        "name": "收藏馆",
        "sort_order": 30,
        "spaces": [
            ("sneakers", "球鞋", 10),
            ("jerseys", "球衣", 20),
            ("figures", "手办", 30),
            ("designer_toys", "潮玩", 40),
            ("other", "其他", 999),
        ],
    },
    {
        "code": "memory",
        "name": "记忆馆",
        "sort_order": 40,
        "spaces": [
            ("gift_box", "礼物盒", 10),
            ("letters", "信件夹", 20),
            ("tickets", "票据墙", 30),
            ("growth_archive", "成长档案", 40),
            ("moments", "重要时刻", 50),
            ("other", "其他", 999),
        ],
    },
    {
        "code": "asset",
        "name": "资产馆",
        "sort_order": 50,
        "spaces": [
            ("garage", "车库", 10),
            ("property", "房产", 20),
            ("other", "其他", 999),
        ],
    },
]


class MySQLService:
    def __init__(self, config):
        self.config = config

    def _connect(self, use_database=True):
        kwargs = {
            "host": self.config["host"],
            "port": self.config["port"],
            "user": self.config["user"],
            "password": self.config["password"],
            "charset": self.config["charset"],
            "cursorclass": DictCursor,
            "autocommit": False,
        }
        if use_database:
            kwargs["database"] = self.config["database"]
        return pymysql.connect(**kwargs)

    def initialize_database(self):
        logger.info(
            "initializing database name=%s host=%s port=%s",
            self.config["database"],
            self.config["host"],
            self.config["port"],
        )
        with self._connect(use_database=False) as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    f"CREATE DATABASE IF NOT EXISTS `{self.config['database']}` "
                    "DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
                )
            connection.commit()

        with self._connect() as connection:
            with connection.cursor() as cursor:
                self._create_halls_table(cursor)
                self._create_spaces_table(cursor)
                self._seed_halls_and_spaces(cursor)
                self._ensure_items_schema(cursor)
                self._create_item_images_table(cursor)
                self._create_users_table(cursor)
            connection.commit()
        logger.info("database initialized tables=halls,spaces,items,item_images,users")

    def _create_halls_table(self, cursor):
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS halls (
                id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
                code VARCHAR(80) NOT NULL,
                name VARCHAR(120) NOT NULL,
                sort_order INT NOT NULL DEFAULT 0,
                created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                PRIMARY KEY (id),
                UNIQUE KEY uk_halls_code (code)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            """
        )

    def _create_spaces_table(self, cursor):
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS spaces (
                id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
                hall_id BIGINT UNSIGNED NOT NULL,
                code VARCHAR(80) NOT NULL,
                name VARCHAR(120) NOT NULL,
                sort_order INT NOT NULL DEFAULT 0,
                created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                PRIMARY KEY (id),
                UNIQUE KEY uk_spaces_hall_code (hall_id, code),
                CONSTRAINT fk_spaces_hall
                    FOREIGN KEY (hall_id) REFERENCES halls(id)
                    ON DELETE CASCADE
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            """
        )

    def _create_users_table(self, cursor):
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
                email VARCHAR(255) NOT NULL,
                password_hash VARCHAR(255) NOT NULL,
                password_salt VARCHAR(64) NOT NULL,
                created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                PRIMARY KEY (id),
                UNIQUE KEY uk_users_email (email)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            """
        )

    def _seed_halls_and_spaces(self, cursor):
        for hall in HALL_DEFINITIONS:
            cursor.execute(
                """
                INSERT INTO halls (code, name, sort_order)
                VALUES (%s, %s, %s)
                ON DUPLICATE KEY UPDATE
                    name = VALUES(name),
                    sort_order = VALUES(sort_order)
                """,
                (hall["code"], hall["name"], hall["sort_order"]),
            )
            cursor.execute("SELECT id FROM halls WHERE code = %s", (hall["code"],))
            hall_id = cursor.fetchone()["id"]
            for code, name, sort_order in hall["spaces"]:
                cursor.execute(
                    """
                    INSERT INTO spaces (hall_id, code, name, sort_order)
                    VALUES (%s, %s, %s, %s)
                    ON DUPLICATE KEY UPDATE
                        name = VALUES(name),
                        sort_order = VALUES(sort_order)
                    """,
                    (hall_id, code, name, sort_order),
                )

    def _ensure_items_schema(self, cursor):
        if not self._table_exists(cursor, "items"):
            self._create_items_table(cursor)
            return

        if self._items_table_is_normalized(cursor):
            return

        legacy_table = f"items_legacy_{datetime.now().strftime('%Y%m%d%H%M%S')}"
        logger.info("migrating legacy items table to normalized schema legacy_table=%s", legacy_table)
        cursor.execute(f"RENAME TABLE items TO {legacy_table}")
        self._create_items_table(cursor)
        self._create_item_images_table(cursor)
        self._migrate_legacy_items(cursor, legacy_table)

    def _create_items_table(self, cursor):
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS items (
                id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
                item_code VARCHAR(40) NOT NULL,
                name VARCHAR(255) NOT NULL,
                purchase_date DATE NULL,
                amount DECIMAL(12, 2) NULL,
                hall_id BIGINT UNSIGNED NOT NULL,
                space_id BIGINT UNSIGNED NOT NULL,
                extra_info TEXT NULL,
                story TEXT NULL,
                purchase_source VARCHAR(500) NULL,
                generation_status VARCHAR(40) NULL,
                generation_prompt TEXT NULL,
                primary_image_id BIGINT UNSIGNED NULL,
                deleted_at TIMESTAMP NULL,
                created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                PRIMARY KEY (id),
                UNIQUE KEY uk_items_item_code (item_code),
                KEY idx_items_hall_space (hall_id, space_id),
                KEY idx_items_deleted_at (deleted_at),
                CONSTRAINT fk_items_hall
                    FOREIGN KEY (hall_id) REFERENCES halls(id),
                CONSTRAINT fk_items_space
                    FOREIGN KEY (space_id) REFERENCES spaces(id)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            """
        )

    def _create_item_images_table(self, cursor):
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS item_images (
                id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
                item_id BIGINT UNSIGNED NOT NULL,
                image_type VARCHAR(40) NOT NULL,
                style VARCHAR(40) NULL,
                path VARCHAR(500) NOT NULL,
                is_primary TINYINT(1) NOT NULL DEFAULT 0,
                generation_prompt TEXT NULL,
                generation_status VARCHAR(40) NULL,
                created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                PRIMARY KEY (id),
                KEY idx_item_images_item_type (item_id, image_type),
                CONSTRAINT fk_item_images_item
                    FOREIGN KEY (item_id) REFERENCES items(id)
                    ON DELETE CASCADE
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            """
        )

    def _table_exists(self, cursor, table_name):
        cursor.execute(
            """
            SELECT COUNT(*) AS count
            FROM information_schema.TABLES
            WHERE TABLE_SCHEMA = %s AND TABLE_NAME = %s
            """,
            (self.config["database"], table_name),
        )
        return cursor.fetchone()["count"] > 0

    def _items_table_is_normalized(self, cursor):
        cursor.execute(
            """
            SELECT DATA_TYPE AS data_type
            FROM information_schema.COLUMNS
            WHERE TABLE_SCHEMA = %s AND TABLE_NAME = 'items' AND COLUMN_NAME = 'hall_id'
            """,
            (self.config["database"],),
        )
        hall_column = cursor.fetchone()
        if not hall_column or hall_column["data_type"].lower() not in {"bigint", "int"}:
            return False

        cursor.execute(
            """
            SELECT COUNT(*) AS count
            FROM information_schema.COLUMNS
            WHERE TABLE_SCHEMA = %s
                AND TABLE_NAME = 'items'
                AND COLUMN_NAME IN ('item_code', 'primary_image_id', 'deleted_at')
            """,
            (self.config["database"],),
        )
        return cursor.fetchone()["count"] == 3

    def _migrate_legacy_items(self, cursor, legacy_table):
        cursor.execute(f"SELECT * FROM {legacy_table} ORDER BY id ASC")
        rows = cursor.fetchall()
        for row in rows:
            hall_id, space_id = self._resolve_hall_space_ids(
                cursor,
                row.get("hall_id"),
                row.get("space_id"),
            )
            item_code = row.get("item_code") or self._make_item_code(row.get("id"), row.get("created_at"))
            cursor.execute(
                """
                INSERT INTO items (
                    id, item_code, name, purchase_date, amount, hall_id, space_id,
                    extra_info, story, purchase_source, generation_status, generation_prompt,
                    created_at, updated_at
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    row["id"],
                    item_code,
                    row["name"],
                    row.get("purchase_date"),
                    row.get("amount"),
                    hall_id,
                    space_id,
                    row.get("extra_info"),
                    row.get("story") or row.get("extra_info"),
                    row.get("purchase_source"),
                    row.get("generation_status"),
                    row.get("generation_prompt"),
                    row.get("created_at") or datetime.now(),
                    row.get("updated_at") or datetime.now(),
                ),
            )
            primary_image_id = None
            seen_paths = set()
            image_specs = [
                ("source", None, row.get("source_image_path"), False),
                ("generated", row.get("style"), row.get("generated_image_path"), True),
                ("generated", row.get("style"), row.get("image_path"), True),
            ]
            for image_type, style, path, is_primary in image_specs:
                if not path or path in seen_paths:
                    continue
                seen_paths.add(path)
                image_id = self._insert_item_image(
                    cursor,
                    row["id"],
                    image_type=image_type,
                    path=path,
                    style=style,
                    is_primary=is_primary,
                    generation_prompt=row.get("generation_prompt") if image_type == "generated" else None,
                    generation_status=row.get("generation_status") if image_type == "generated" else None,
                )
                if is_primary:
                    primary_image_id = image_id
            if primary_image_id:
                cursor.execute("UPDATE items SET primary_image_id = %s WHERE id = %s", (primary_image_id, row["id"]))
        logger.info("migrated legacy items count=%s legacy_table=%s", len(rows), legacy_table)

    def create_or_update_user(self, email, password):
        password_salt = secrets.token_hex(16)
        password_hash = hash_password(password, password_salt)
        with self._connect() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO users (email, password_hash, password_salt)
                    VALUES (%s, %s, %s)
                    ON DUPLICATE KEY UPDATE
                        password_hash = VALUES(password_hash),
                        password_salt = VALUES(password_salt)
                    """,
                    (email, password_hash, password_salt),
                )
                cursor.execute("SELECT id, email, created_at, updated_at FROM users WHERE email = %s", (email,))
                row = cursor.fetchone()
            connection.commit()
        logger.info("created or updated user id=%s email=%s", row["id"], email)
        return self._serialize_user(row)

    def find_user_by_email(self, email):
        with self._connect() as connection:
            with connection.cursor() as cursor:
                cursor.execute("SELECT id, email, created_at, updated_at FROM users WHERE email = %s", (email,))
                row = cursor.fetchone()
        return self._serialize_user(row) if row else None

    def create_item(
        self,
        name,
        purchase_date=None,
        amount=None,
        extra_info=None,
        style=None,
        generation_status=None,
        story=None,
        purchase_source=None,
        hall_id=None,
        space_id=None,
    ):
        with self._connect() as connection:
            with connection.cursor() as cursor:
                resolved_hall_id, resolved_space_id = self._resolve_hall_space_ids(cursor, hall_id, space_id)
                pending_code = f"PENDING-{secrets.token_hex(8)}"
                cursor.execute(
                    """
                    INSERT INTO items (
                        item_code, name, purchase_date, amount, hall_id, space_id,
                        extra_info, story, purchase_source, generation_status
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        pending_code,
                        name,
                        purchase_date,
                        amount,
                        resolved_hall_id,
                        resolved_space_id,
                        extra_info,
                        story,
                        purchase_source,
                        generation_status,
                    ),
                )
                item_id = cursor.lastrowid
                item_code = self._make_item_code(item_id)
                cursor.execute("UPDATE items SET item_code = %s WHERE id = %s", (item_code, item_id))
            connection.commit()
        logger.info("created item id=%s code=%s name=%s style=%s hall=%s space=%s", item_id, item_code, name, style, hall_id, space_id)
        return item_id

    def update_item_images(
        self,
        item_id,
        source_image_path=None,
        generated_image_path=None,
        generation_status=None,
        generation_prompt=None,
    ):
        with self._connect() as connection:
            with connection.cursor() as cursor:
                cursor.execute("SELECT id FROM items WHERE id = %s AND deleted_at IS NULL", (item_id,))
                if not cursor.fetchone():
                    connection.rollback()
                    return

                if source_image_path is not None:
                    self._insert_item_image(
                        cursor,
                        item_id,
                        image_type="source",
                        path=source_image_path,
                        is_primary=False,
                    )

                if generated_image_path is not None:
                    cursor.execute("UPDATE item_images SET is_primary = 0 WHERE item_id = %s", (item_id,))
                    generated_image_id = self._insert_item_image(
                        cursor,
                        item_id,
                        image_type="generated",
                        path=generated_image_path,
                        style="beads",
                        is_primary=True,
                        generation_prompt=generation_prompt,
                        generation_status=generation_status,
                    )
                    cursor.execute("UPDATE items SET primary_image_id = %s WHERE id = %s", (generated_image_id, item_id))

                updates = []
                values = []
                if generation_status is not None:
                    updates.append("generation_status = %s")
                    values.append(generation_status)
                if generation_prompt is not None:
                    updates.append("generation_prompt = %s")
                    values.append(generation_prompt)
                if updates:
                    values.append(item_id)
                    cursor.execute(f"UPDATE items SET {', '.join(updates)} WHERE id = %s", tuple(values))
            connection.commit()
        logger.info("updated item images id=%s source=%s generated=%s", item_id, bool(source_image_path), bool(generated_image_path))

    def _insert_item_image(
        self,
        cursor,
        item_id,
        image_type,
        path,
        style=None,
        is_primary=False,
        generation_prompt=None,
        generation_status=None,
    ):
        cursor.execute(
            """
            INSERT INTO item_images (
                item_id, image_type, style, path, is_primary,
                generation_prompt, generation_status
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """,
            (
                item_id,
                image_type,
                style,
                path,
                1 if is_primary else 0,
                generation_prompt,
                generation_status,
            ),
        )
        return cursor.lastrowid

    def update_item(
        self,
        item_id,
        name,
        purchase_date=None,
        amount=None,
        extra_info=None,
        story=None,
        purchase_source=None,
    ):
        with self._connect() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    UPDATE items
                    SET
                        name = %s,
                        purchase_date = %s,
                        amount = %s,
                        extra_info = %s,
                        story = %s,
                        purchase_source = %s
                    WHERE id = %s AND deleted_at IS NULL
                    """,
                    (name, purchase_date, amount, extra_info, story, purchase_source, item_id),
                )
                affected_rows = cursor.rowcount
            connection.commit()
        logger.info("updated item id=%s affected_rows=%s", item_id, affected_rows)
        return affected_rows > 0

    def delete_item(self, item_id):
        with self._connect() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT path
                    FROM item_images
                    WHERE item_id = %s
                    """,
                    (item_id,),
                )
                image_rows = cursor.fetchall()
                cursor.execute(
                    "UPDATE items SET deleted_at = CURRENT_TIMESTAMP WHERE id = %s AND deleted_at IS NULL",
                    (item_id,),
                )
                if cursor.rowcount == 0:
                    connection.rollback()
                    logger.info("delete item id=%s found=false", item_id)
                    return None
            connection.commit()

        logger.info("soft deleted item id=%s image_count=%s", item_id, len(image_rows))
        return {f"path_{index}": row["path"] for index, row in enumerate(image_rows)}

    def list_items(self):
        with self._connect() as connection:
            with connection.cursor() as cursor:
                cursor.execute(self._item_select_sql() + " ORDER BY i.created_at DESC, i.id DESC")
                rows = cursor.fetchall()
        logger.info("listed items count=%s", len(rows))
        return [self._serialize_item(row) for row in rows]

    def get_item(self, item_id):
        with self._connect() as connection:
            with connection.cursor() as cursor:
                cursor.execute(self._item_select_sql() + " AND i.id = %s", (item_id,))
                row = cursor.fetchone()
        logger.info("get item id=%s found=%s", item_id, bool(row))
        return self._serialize_item(row) if row else None

    def _item_select_sql(self):
        return """
            SELECT
                i.id,
                i.item_code,
                i.name,
                i.purchase_date,
                i.amount,
                i.extra_info,
                i.story,
                i.purchase_source,
                i.generation_status,
                i.generation_prompt,
                i.primary_image_id,
                i.created_at,
                i.updated_at,
                h.id AS hall_record_id,
                h.code AS hall_code,
                h.name AS hall_name,
                s.id AS space_record_id,
                s.code AS space_code,
                s.name AS space_name,
                (
                    SELECT path
                    FROM item_images
                    WHERE item_id = i.id AND id = i.primary_image_id
                    LIMIT 1
                ) AS primary_image_path,
                (
                    SELECT path
                    FROM item_images
                    WHERE item_id = i.id AND image_type = 'source'
                    ORDER BY id DESC
                    LIMIT 1
                ) AS source_image_path,
                (
                    SELECT path
                    FROM item_images
                    WHERE item_id = i.id AND image_type = 'generated'
                    ORDER BY id DESC
                    LIMIT 1
                ) AS generated_image_path,
                (
                    SELECT style
                    FROM item_images
                    WHERE item_id = i.id AND image_type = 'generated'
                    ORDER BY id DESC
                    LIMIT 1
                ) AS style
            FROM items i
            JOIN halls h ON h.id = i.hall_id
            JOIN spaces s ON s.id = i.space_id
            WHERE i.deleted_at IS NULL
        """

    def get_summary(self):
        with self._connect() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT
                        COUNT(*) AS item_count,
                        COALESCE(SUM(amount), 0) AS total_amount
                    FROM items
                    WHERE deleted_at IS NULL
                    """
                )
                row = cursor.fetchone()
                cursor.execute(
                    """
                    SELECT COUNT(DISTINCT im.item_id) AS image_count
                    FROM item_images im
                    JOIN items i ON i.id = im.item_id
                    WHERE im.image_type = 'generated'
                        AND i.deleted_at IS NULL
                    """
                )
                image_row = cursor.fetchone()

        return {
            "item_count": int(row["item_count"] or 0),
            "total_amount": str(row["total_amount"] or "0.00"),
            "image_count": int(image_row["image_count"] or 0),
        }

    def _resolve_hall_space_ids(self, cursor, hall_code, space_code):
        normalized_hall = hall_code or "life"
        normalized_space = space_code or "other"
        cursor.execute("SELECT id FROM halls WHERE code = %s", (normalized_hall,))
        hall = cursor.fetchone()
        if not hall:
            normalized_hall = "life"
            cursor.execute("SELECT id FROM halls WHERE code = %s", (normalized_hall,))
            hall = cursor.fetchone()

        cursor.execute(
            "SELECT id FROM spaces WHERE hall_id = %s AND code = %s",
            (hall["id"], normalized_space),
        )
        space = cursor.fetchone()
        if not space:
            cursor.execute(
                "SELECT id FROM spaces WHERE hall_id = %s AND code = 'other'",
                (hall["id"],),
            )
            space = cursor.fetchone()
        return hall["id"], space["id"]

    def _make_item_code(self, item_id, created_at=None):
        if isinstance(created_at, str):
            try:
                created_at = datetime.fromisoformat(created_at)
            except ValueError:
                created_at = None
        stamp = (created_at or datetime.now()).strftime("%Y%m%d")
        return f"OWNLY-{stamp}-{int(item_id):06d}"

    def _serialize_item(self, row):
        if not row:
            return None

        image_path = row.get("primary_image_path") or row.get("generated_image_path") or row.get("source_image_path")
        return {
            "id": row["id"],
            "item_code": row["item_code"],
            "name": row["name"],
            "purchase_date": self._serialize_value(row["purchase_date"]),
            "amount": self._serialize_value(row["amount"]),
            "image_path": image_path,
            "source_image_path": row.get("source_image_path"),
            "generated_image_path": row.get("generated_image_path"),
            "style": row.get("style"),
            "generation_status": row.get("generation_status"),
            "generation_prompt": row.get("generation_prompt"),
            "hall_id": row.get("hall_code"),
            "space_id": row.get("space_code"),
            "hall_record_id": row.get("hall_record_id"),
            "space_record_id": row.get("space_record_id"),
            "hall_name": row.get("hall_name"),
            "space_name": row.get("space_name"),
            "extra_info": row["extra_info"],
            "story": row.get("story") or row["extra_info"],
            "purchase_source": row.get("purchase_source"),
            "created_at": self._serialize_value(row["created_at"]),
            "updated_at": self._serialize_value(row["updated_at"]),
        }

    def _serialize_value(self, value):
        if isinstance(value, Decimal):
            return str(value)
        if isinstance(value, (date, datetime)):
            return value.isoformat()
        return value

    def _serialize_user(self, row):
        if not row:
            return None
        return {
            "id": row["id"],
            "email": row["email"],
            "created_at": self._serialize_value(row["created_at"]),
            "updated_at": self._serialize_value(row["updated_at"]),
        }


def hash_password(password, salt):
    return hashlib.pbkdf2_hmac(
        "sha256",
        (password or "").encode("utf-8"),
        salt.encode("utf-8"),
        120000,
    ).hex()


mysql_service = MySQLService(MYSQL_CONFIG)
