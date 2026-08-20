from flask import Flask, render_template, request, redirect, session, url_for, flash, jsonify, Response, make_response
import mysql.connector
from mysql.connector import Error
from markupsafe import Markup, escape
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import os
from datetime import timedelta, date
import time
from urllib.parse import quote_plus
import uuid

# =====================================================
# FLASK APP CONFIGURATION
# =====================================================
app = Flask(__name__)

app.secret_key = os.environ.get('FLASK_SECRET_KEY', 'dev-local-secret-key-change-me')
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(days=7)
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'

# =====================================================
# CONSTANTS
# =====================================================
PASSWORD_MIN_COLUMN_LEN = 128
ALLOWED_IMAGE_EXTENSIONS = {'jpg', 'jpeg', 'png', 'webp'}

# =====================================================
# KONSTANTA ONGKIR
# =====================================================

# Alamat resto untuk pickup
RESTO_ADDRESS = "Jl. Puri Kencana 1, Cimahi Utara, Kota Cimahi, Jawa Barat"
RESTO_NAME = "SAOSinnchef"
ONGKIR_PER_KM = 2500
MIN_ONGKIR = 5000
DEFAULT_JARAK = 15  # km, untuk alamat yang tidak dikenali

# Data jarak berdasarkan kata kunci di alamat (tanpa API)
AREA_JARAK = [
    ("cipageran", 2),
    ("cimahi utara", 2),
    ("cimahi tengah", 4),
    ("cimahi selatan", 6),
    ("melong", 6),
    ("cimindi", 10),
    ("bandung", 10),
    ("pasteur", 14),
    ("sukajadi", 14),
    ("cimahi", 4),
]

ORDER_STATUS_WAITING_CONFIRMATION = 'menunggu konfirmasi'
ORDER_STATUS_PROCESSING = 'diproses'
ORDER_STATUS_READY_TO_SHIP = 'siap dikirim'
ORDER_STATUS_READY_TO_PICKUP = 'siap diambil'
ORDER_STATUS_DELIVERING = 'dikirim'
ORDER_STATUS_DONE = 'selesai'
ORDER_STATUS_CANCELED = 'dibatalkan'
ORDER_STATUS_CHOICES = (
    ORDER_STATUS_WAITING_CONFIRMATION,
    ORDER_STATUS_PROCESSING,
    ORDER_STATUS_READY_TO_SHIP,
    ORDER_STATUS_READY_TO_PICKUP,
    ORDER_STATUS_DELIVERING,
    ORDER_STATUS_DONE,
    ORDER_STATUS_CANCELED,
)
ORDER_STATUS_LABELS = {
    ORDER_STATUS_WAITING_CONFIRMATION: 'Menunggu Konfirmasi',
    ORDER_STATUS_PROCESSING: 'Diproses',
    ORDER_STATUS_READY_TO_SHIP: 'Siap Dikirim',
    ORDER_STATUS_READY_TO_PICKUP: 'Siap Diambil',
    ORDER_STATUS_DELIVERING: 'Dikirim',
    ORDER_STATUS_DONE: 'Selesai',
    ORDER_STATUS_CANCELED: 'Dibatalkan',
    'menunggu': 'Menunggu Konfirmasi',
}
PAYMENT_STATUS_LABELS = {
    'pending': 'Pending',
    'sudah bayar': 'Lunas',
    'paid': 'Lunas',
    'belum bayar': 'Pending',
    'ditolak': 'Gagal',
    'failed': 'Gagal',
}
DELIVERY_STATUS_LABELS = {
    'menunggu kurir': 'Menunggu Kurir',
    'sedang di antar': 'Sedang Diantar',
    'selesai': 'Sampai',
    'dibatalkan': 'Dibatalkan',
}
ROLE_LABELS = {
    'admin': 'Admin',
    'kasir': 'Kasir',
    'kurir': 'Kurir',
    'pembeli': 'Pembeli',
}
INDONESIAN_MONTH_NAMES = (
    'Januari', 'Februari', 'Maret', 'April', 'Mei', 'Juni',
    'Juli', 'Agustus', 'September', 'Oktober', 'November', 'Desember',
)

# Database Configuration
DB_HOST = os.environ.get('DB_HOST', 'localhost')
DB_USER = os.environ.get('DB_USER', 'root')
DB_PASSWORD = os.environ.get('DB_PASSWORD', '')
DB_NAME = os.environ.get('DB_NAME', 'db_makanan_haidar')


@app.template_filter('status_class')
def status_class_filter(value):
    return str(value or '').strip().lower().replace(' ', '-')


@app.template_filter('order_status_label')
def order_status_label_filter(value):
    normalized = str(value or '').strip().lower()
    return ORDER_STATUS_LABELS.get(normalized, value or '-')


@app.template_filter('payment_status_label')
def payment_status_label_filter(value):
    normalized = str(value or '').strip().lower()
    return PAYMENT_STATUS_LABELS.get(normalized, value or '-')


@app.template_filter('delivery_status_label')
def delivery_status_label_filter(value):
    normalized = str(value or '').strip().lower()
    return DELIVERY_STATUS_LABELS.get(normalized, value or '-')

# Untuk mengubah total detik menjadi format teks
def format_duration_label(total_seconds, empty_label='-'):
    try:
        if total_seconds is None:
            return empty_label
        seconds = int(float(total_seconds))
    except (TypeError, ValueError):
        return empty_label

    if seconds <= 0:
        return empty_label
    if seconds < 60:
        return '< 1 menit'

    total_minutes = seconds // 60
    hours, minutes = divmod(total_minutes, 60)
    if hours:
        return f'{hours} jam {minutes} menit' if minutes else f'{hours} jam'
    return f'{total_minutes} menit'


def parse_iso_date(raw_value):
    raw = str(raw_value or '').strip()
    if not raw:
        return None
    try:
        return date.fromisoformat(raw)
    except ValueError:
        return None

# Untuk mengubah tanggal menjadi format Indonesia
def format_date_indonesian(value, empty_label='-'):
    if not value:
        return empty_label
    month_index = int(getattr(value, 'month', 0) or 0)
    if 1 <= month_index <= 12:
        month_label = INDONESIAN_MONTH_NAMES[month_index - 1]
    else:
        month_label = f'{month_index:02d}'
    return f"{int(value.day):02d} {month_label} {int(value.year)}"

#nampilkan pariode laporan
def build_report_period_display(report_filters):
    start_date = report_filters.get('start_date')
    end_date = report_filters.get('end_date')

    if start_date and end_date:
        if start_date == end_date:
            return format_date_indonesian(start_date)
        return f"{format_date_indonesian(start_date)} s/d {format_date_indonesian(end_date)}"
    if start_date:
        return f"Mulai {format_date_indonesian(start_date)}"
    if end_date:
        return f"Sampai {format_date_indonesian(end_date)}"
    return 'Semua tanggal pesanan'

# Untuk menentukan tanggal awal dan akhir otomatis berdasarkan data pesanan yang ada
def build_report_date_range(report_filters, rows=None):
    start_value = report_filters.get('start_date')
    end_value = report_filters.get('end_date')

    dated_rows = [row.get('tgl_pesan') for row in (rows or []) if row.get('tgl_pesan')]
    if dated_rows:
        if not start_value:
            start_value = min(dated_rows)
        if not end_value:
            end_value = max(dated_rows)

    return {
        'from_label': format_date_indonesian(start_value),
        'to_label': format_date_indonesian(end_value),
    }

# Untuk memproses filter laporan dari input user
def resolve_report_filters(args):
    today = date.today()
    scope = str(args.get('scope') or '').strip().lower()
    start_date = parse_iso_date(args.get('start_date'))
    end_date = parse_iso_date(args.get('end_date'))

    if start_date or end_date:
        scope = 'custom'
    elif scope == 'today':
        start_date = today
        end_date = today
    elif scope == 'month':
        start_date = today.replace(day=1)
        end_date = today
    else:
        scope = 'all'

    if start_date and end_date and start_date > end_date:
        start_date, end_date = end_date, start_date

    start_value = start_date.isoformat() if scope == 'custom' and start_date else ''
    end_value = end_date.isoformat() if scope == 'custom' and end_date else ''

    if scope == 'today':
        label = f'Hari ini ({today.strftime("%d-%m-%Y")})'
    elif scope == 'month':
        label = f'Bulan ini ({start_date.strftime("%d-%m-%Y")} s/d {end_date.strftime("%d-%m-%Y")})'
    elif start_date and end_date:
        label = f'{start_date.strftime("%d-%m-%Y")} s/d {end_date.strftime("%d-%m-%Y")}'
    elif start_date:
        label = f'Mulai {start_date.strftime("%d-%m-%Y")}'
    elif end_date:
        label = f'Sampai {end_date.strftime("%d-%m-%Y")}'
    else:
        label = 'Semua tanggal pesanan'

    return {
        'scope': scope,
        'start_date': start_date,
        'end_date': end_date,
        'start_date_value': start_value,
        'end_date_value': end_value,
        'label': label,
        'is_filtered': bool(start_date or end_date),
    }

# Untuk membuat query SQL filter tanggal secara otomatis sesuai rentang yang dipilih
def build_date_filter_clause(column_expression, start_date=None, end_date=None):
    clauses = []
    params = []

    if start_date:
        clauses.append(f"DATE({column_expression}) >= %s")
        params.append(start_date.isoformat())
    if end_date:
        clauses.append(f"DATE({column_expression}) <= %s")
        params.append(end_date.isoformat())

    if not clauses:
        return '', []
    return ' AND ' + ' AND '.join(clauses), params


def fetch_sales_report_rows(cursor, report_date_clause='', report_date_params=None, excluded_statuses=None):
    excluded = [
        str(status).strip().lower()
        for status in (excluded_statuses or [ORDER_STATUS_CANCELED])
        if str(status or '').strip()
    ]
    status_clause = ''
    params = []

    if excluded:
        placeholders = ', '.join(['%s'] * len(excluded))
        status_clause = f" AND LOWER(COALESCE(p.status_pesanan, '')) NOT IN ({placeholders})"
        params.extend(excluded)

    if report_date_params:
        params.extend(report_date_params)

    cursor.execute(
        """
            SELECT
                p.id_pesanan,
                p.tgl_pesan,
                u.nama AS nama_pelanggan,
                CASE
                    WHEN LOWER(COALESCE(u.role, '')) = 'pembeli' THEN 'online'
                    ELSE 'offline'
                END AS jenis_pesanan,
                m.nama_menu,
                d.jumlah,
                d.harga,
                (d.jumlah * d.harga) AS line_total
            FROM tbl_detail_pesanan_haidar d
            JOIN tbl_pesanan_haidar p ON p.id_pesanan = d.id_pesanan
            JOIN tbl_menu_haidar m ON m.id_menu = d.id_menu
            JOIN tbl_user_haidar u ON u.id_user = p.id_user
            WHERE 1=1
        """ + status_clause + report_date_clause + """
            ORDER BY p.tgl_pesan DESC, p.id_pesanan DESC, m.nama_menu ASC
        """,
        tuple(params)
    )
    rows = cursor.fetchall()
    subtotal = sum((row.get('line_total') or 0) for row in rows)
    return rows, subtotal


def pick_last_non_empty(values):
    cleaned = [str(value).strip() for value in values if str(value or '').strip()]
    return cleaned[-1] if cleaned else ''


def normalize_shipping_address(value):
    raw_value = str(value or '').replace('\r', '\n')
    lines = [line.strip() for line in raw_value.splitlines() if line.strip()]
    return '\n'.join(lines)


def build_google_maps_search_url(address):
    cleaned = normalize_shipping_address(address)
    if not cleaned:
        return ''
    query = quote_plus(cleaned.replace('\n', ', '))
    return f'https://www.google.com/maps/search/?api=1&query={query}'


@app.template_filter('shipping_address_html')
def shipping_address_html_filter(value):
    cleaned = normalize_shipping_address(value)
    if not cleaned:
        return Markup('-')

    safe_lines = [escape(line) for line in cleaned.splitlines()]
    safe_address = Markup('<br>').join(safe_lines)
    maps_url = build_google_maps_search_url(cleaned)

    if not maps_url:
        return safe_address

    return Markup(
        '{}<br><a class="google-maps-link" href="{}" target="_blank" rel="noopener noreferrer" '
        'style="display:inline-block;margin-top:6px;color:#2563eb;'
        'font-size:12px;font-weight:600;text-decoration:none;">'
        'Buka di Google Maps</a>'
    ).format(safe_address, escape(maps_url))


def map_status_to_delivery_stage(status_pesanan):
    normalized = str(status_pesanan or '').strip().lower()
    if normalized == ORDER_STATUS_READY_TO_SHIP:
        return 'menunggu kurir'
    if normalized == ORDER_STATUS_DELIVERING:
        return 'sedang di antar'
    if normalized == ORDER_STATUS_DONE:
        return 'selesai'
    if normalized == ORDER_STATUS_CANCELED:
        return 'dibatalkan'
    return None

"""membangun fragmen sql untuk melacak stempel waktu di seluruh alur kerja pesanan."""
def build_order_status_update(new_status, kurir_id=None):
    normalized = str(new_status or '').strip().lower()
    assignments = ["status_pesanan=%s"]
    params = [normalized]

    if normalized in {ORDER_STATUS_WAITING_CONFIRMATION, ORDER_STATUS_PROCESSING}:
        assignments.append("status_pengiriman=NULL")

    if normalized == ORDER_STATUS_WAITING_CONFIRMATION:
        assignments.append("kurir_id=NULL")
        assignments.append("tgl_diproses=NULL")
        assignments.append("tgl_siap_dikirim=NULL")
        assignments.append("tgl_dikirim=NULL")
        assignments.append("tgl_selesai=NULL")
    elif normalized == ORDER_STATUS_PROCESSING:
        assignments.append("kurir_id=NULL")
        assignments.append("tgl_diproses=COALESCE(tgl_diproses, NOW())")
        assignments.append("tgl_siap_dikirim=NULL")
        assignments.append("tgl_dikirim=NULL")
        assignments.append("tgl_selesai=NULL")
    elif normalized == ORDER_STATUS_READY_TO_SHIP:
        assignments.append("status_pengiriman='menunggu kurir'")
        assignments.append("kurir_id=NULL")
        assignments.append("tgl_diproses=COALESCE(tgl_diproses, NOW())")
        assignments.append("tgl_siap_dikirim=NOW()")
        assignments.append("tgl_dikirim=NULL")
        assignments.append("tgl_selesai=NULL")
    elif normalized == ORDER_STATUS_READY_TO_PICKUP:
        assignments.append("status_pengiriman='siap diambil'")
        assignments.append("kurir_id=NULL")
        assignments.append("tgl_diproses=COALESCE(tgl_diproses, NOW())")
        assignments.append("tgl_siap_dikirim=NOW()")
        assignments.append("tgl_dikirim=NULL")
        assignments.append("tgl_selesai=NULL")
    elif normalized == ORDER_STATUS_DELIVERING:
        assignments.append("status_pengiriman='sedang di antar'")
        assignments.append("tgl_diproses=COALESCE(tgl_diproses, NOW())")
        assignments.append("tgl_siap_dikirim=COALESCE(tgl_siap_dikirim, NOW())")
        assignments.append("tgl_dikirim=NOW()")
        assignments.append("tgl_selesai=NULL")
        if kurir_id is not None:
            assignments.append("kurir_id=%s")
            params.append(kurir_id)
    elif normalized == ORDER_STATUS_DONE:
        assignments.append("status_pengiriman='selesai'")
        assignments.append("tgl_diproses=COALESCE(tgl_diproses, NOW())")
        assignments.append("tgl_siap_dikirim=COALESCE(tgl_siap_dikirim, NOW())")
        assignments.append("tgl_dikirim=COALESCE(tgl_dikirim, NOW())")
        assignments.append("tgl_selesai=NOW()")
    elif normalized == ORDER_STATUS_CANCELED:
        assignments.append("status_pengiriman='dibatalkan'")

    return assignments, params

# =====================================================
# DATABASE CONNECTION
# =====================================================
def get_db_connection():
    try:
        connection = mysql.connector.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME
        )
        return connection
    except Error as e:
        print("Error koneksi database:", e)
        return None

# =====================================================
# DATABASE UTILITY FUNCTIONS
# =====================================================
def get_recent_users(limit=8):
    """Ambil pengguna terbaru dari database"""
    db = get_db_connection()
    if db is None:
        return []

    try:
        cursor = db.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT id_user, username, nama, role
            FROM tbl_user_haidar
            ORDER BY id_user DESC
            LIMIT %s
            """,
            (limit,)
        )
        rows = cursor.fetchall()
        cursor.close()
        db.close()
        return rows
    except Error:
        try:
            cursor.close()
            db.close()
        except Exception:
            pass
        return []


def ensure_login_activity_table():
    """Pastikan tabel aktivitas login tersedia untuk kebutuhan laporan admin."""
    db = get_db_connection()
    if db is None:
        return False

    cursor = None
    try:
        cursor = db.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS tbl_login_activity_haidar (
                id_login INT AUTO_INCREMENT PRIMARY KEY,
                id_user INT NOT NULL,
                username VARCHAR(100) NULL,
                nama VARCHAR(100) NULL,
                role VARCHAR(30) NULL,
                ip_address VARCHAR(100) NULL,
                login_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                INDEX idx_login_activity_user (id_user),
                INDEX idx_login_activity_at (login_at)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            """
        )
        db.commit()
        return True
    except Error as e:
        print(f"ensure_login_activity_table ERROR: {e}")
        try:
            db.rollback()
        except Exception:
            pass
        return False
    finally:
        if cursor:
            try:
                cursor.close()
            except Exception:
                pass
        try:
            db.close()
        except Exception:
            pass


def get_request_ip_address():
    """Ambil IP klien secara terbaik untuk log aktivitas login."""
    forwarded_for = (request.headers.get('X-Forwarded-For') or '').split(',')[0].strip()
    if forwarded_for:
        return forwarded_for[:100]

    real_ip = (request.headers.get('X-Real-IP') or '').strip()
    if real_ip:
        return real_ip[:100]

    return str(request.remote_addr or '-').strip()[:100]

# login aktivitas
def record_login_activity(user):
    """Simpan log aktivitas login tanpa mengganggu alur login jika terjadi kegagalan."""
    if not user or not ensure_login_activity_table():
        return False

    db = get_db_connection()
    if db is None:
        return False

    cursor = None
    try:
        cursor = db.cursor()
        cursor.execute(
            """
            INSERT INTO tbl_login_activity_haidar (id_user, username, nama, role, ip_address)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (
                user.get('id_user'),
                user.get('username'),
                user.get('nama'),
                user.get('role'),
                get_request_ip_address(),
            )
        )
        db.commit()
        return True
    except Error as e:
        print(f"record_login_activity ERROR: {e}")
        try:
            db.rollback()
        except Exception:
            pass
        return False
    finally:
        if cursor:
            try:
                cursor.close()
            except Exception:
                pass
        try:
            db.close()
        except Exception:
            pass

"""Dapatkan panjang kolom kata sandi untuk validasi hash."""
def get_password_column_length():
    db = get_db_connection()
    if db is None:
        return None

    try:
        cursor = db.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT CHARACTER_MAXIMUM_LENGTH AS max_len
            FROM information_schema.COLUMNS
            WHERE TABLE_SCHEMA = DATABASE()
              AND TABLE_NAME = 'tbl_user_haidar'
              AND COLUMN_NAME = 'password'
            LIMIT 1
            """
        )
        row = cursor.fetchone()
        cursor.close()
        db.close()
        if not row:
            return None
        return row.get('max_len')
    except Error:
        try:
            cursor.close()
            db.close()
        except Exception:
            pass
        return None


def get_db_connection():
    """Membuat koneksi ke database MySQL."""
    try:
        connection = mysql.connector.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME
        )
        return connection
    except Error as e:
        print("Error koneksi database:", e)
        return None


def ensure_kurir_columns():
    """Pastikan kolom status_kurir ada di tabel user."""
    db = get_db_connection()
    if db is None:
        return False

    cursor = None
    try:
        cursor = db.cursor(dictionary=True)
        cursor.execute("""
            SELECT COLUMN_NAME
            FROM information_schema.COLUMNS
            WHERE TABLE_SCHEMA = DATABASE()
              AND TABLE_NAME = 'tbl_user_haidar'
              AND COLUMN_NAME = 'status_kurir'
            LIMIT 1
        """)
        if not cursor.fetchone():
            cursor.close()
            cursor = db.cursor()
            cursor.execute("""
                ALTER TABLE tbl_user_haidar 
                ADD COLUMN status_kurir VARCHAR(20) DEFAULT 'tersedia'
            """)
            db.commit()

        return True
    except Error as e:
        print(f"ensure_kurir_columns ERROR: {e}")
        try:
            db.rollback()
        except Exception:
            pass
        return False
    finally:
        if cursor:
            try:
                cursor.close()
            except Exception:
                pass
        try:
            db.close()
        except Exception:
            pass


def assign_order_to_available_kurir(id_pesanan):
    """Cari kurir dengan status 'tersedia' dan berikan pesanan kepadanya.

    Setelah assign, pesanan langsung dipindahkan ke status 'dikirim'.
    """
    if not ensure_kurir_columns():
        return None

    db = get_db_connection()
    if db is None:
        return None

    cursor = None
    try:
        cursor = db.cursor(dictionary=True)
        db.start_transaction()

        cursor.execute("""
            SELECT id_user, nama
            FROM tbl_user_haidar
            WHERE role = 'kurir'
              AND (status_kurir = 'tersedia' OR status_kurir IS NULL)
            ORDER BY id_user ASC
            LIMIT 1
            FOR UPDATE
        """)
        kurir = cursor.fetchone()

        if not kurir:
            db.rollback()
            return None

        cursor.execute("""
            UPDATE tbl_user_haidar
            SET status_kurir = 'sedang mengantar'
            WHERE id_user = %s
        """, (kurir['id_user'],))

        # Langsung set pesanan menjadi dikirim dan rekam tgl_dikirim.
        assignments, params = build_order_status_update(ORDER_STATUS_DELIVERING, kurir_id=kurir['id_user'])
        params.append(id_pesanan)
        cursor.execute(
            f"""
            UPDATE tbl_pesanan_haidar
            SET {', '.join(assignments)}
            WHERE id_pesanan = %s
            """,
            tuple(params)
        )

        db.commit()
        return kurir

    except Error as e:
        print(f"assign_order_to_available_kurir ERROR: {e}")
        try:
            db.rollback()
        except Exception:
            pass
        return None
    finally:
        if cursor:
            try:
                cursor.close()
            except Exception:
                pass
        try:
            db.close()
        except Exception:
            pass

#---- membuat tabel ulasan ----#
def ensure_ulasan_table():
    db = get_db_connection()
    if db is None:
        return
    try:
        cursor = db.cursor()
        cursor.execute(
            """
                CREATE TABLE IF NOT EXISTS tbl_ulasan_haidar (
                    id_ulasan INT AUTO_INCREMENT PRIMARY KEY,
                    id_pesanan INT NOT NULL,
                    id_menu INT NOT NULL,
                    id_user INT NOT NULL,
                    rating TINYINT NOT NULL,
                    ulasan TEXT NULL,
                    tgl_ulasan DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE KEY uq_ulasan_order_menu_user (id_pesanan, id_menu, id_user)
                )
            """
        )
        db.commit()
        cursor.close()
        db.close()
    except Error:
        try:
            db.rollback()
            cursor.close()
            db.close()
        except Exception:
            pass


def normalize_payment_methods(raw_method):
    """Normalisasi metode pembayaran dari data form."""
    method = (raw_method or '').strip().lower()
    if method == 'tunai':
        return 'tunai', 'tunai'
    if method == 'qris':
        return 'qris', 'qris'
    if method == 'transfer':
        return 'transfer', 'transfer'
    return 'tunai', 'tunai'


def ensure_pesanan_payment_column():
    """Pastikan kolom metode pembayaran tersedia di tabel pesanan."""
    db = get_db_connection()
    if db is None:
        return

    cursor = None
    try:
        cursor = db.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT COLUMN_NAME
            FROM information_schema.COLUMNS
            WHERE TABLE_SCHEMA = DATABASE()
              AND TABLE_NAME = 'tbl_pesanan_haidar'
              AND COLUMN_NAME = 'metode_pembayaran'
            LIMIT 1
            """
        )
        exists = cursor.fetchone()
        cursor.close()
        cursor = None

        if not exists:
            cursor = db.cursor()
            cursor.execute("ALTER TABLE tbl_pesanan_haidar ADD COLUMN metode_pembayaran VARCHAR(20) NULL")
            db.commit()
    except Error:
        try:
            db.rollback()
        except Exception:
            pass
    finally:
        if cursor:
            try:
                cursor.close()
            except Exception:
                pass
        db.close()


def ensure_user_contact_columns():
    """Pastikan kolom alamat dan telp ada di tabel user."""
    db = get_db_connection()
    if db is None:
        return False

    cursor = None
    try:
        cursor = db.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT COLUMN_NAME
            FROM information_schema.COLUMNS
            WHERE TABLE_SCHEMA = DATABASE()
              AND TABLE_NAME = 'tbl_user_haidar'
              AND COLUMN_NAME = 'alamat'
            LIMIT 1
            """
        )
        if not cursor.fetchone():
            cursor.close()
            cursor = db.cursor()
            cursor.execute("ALTER TABLE tbl_user_haidar ADD COLUMN alamat TEXT NULL")

        cursor.close()
        cursor = db.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT COLUMN_NAME
            FROM information_schema.COLUMNS
            WHERE TABLE_SCHEMA = DATABASE()
              AND TABLE_NAME = 'tbl_user_haidar'
              AND COLUMN_NAME = 'telp'
            LIMIT 1
            """
        )
        if not cursor.fetchone():
            cursor.close()
            cursor = db.cursor()
            cursor.execute("ALTER TABLE tbl_user_haidar ADD COLUMN telp VARCHAR(20) NULL")

        db.commit()
        return True
    except Error as e:
        print(f"ensure_user_contact_columns ERROR: {e}")
        try:
            db.rollback()
        except Exception:
            pass
        return False
    finally:
        if cursor:
            try:
                cursor.close()
            except Exception:
                pass
        try:
            db.close()
        except Exception:
            pass


def ensure_pembayaran_table():
    """Pastikan tabel pembayaran ada dan mengisi data lama dari versi sebelumnya."""
    db = get_db_connection()
    if db is None:
        return

    cursor = None
    try:
        cursor = db.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS tbl_pembayaran_haidar (
                id_pembayaran INT AUTO_INCREMENT PRIMARY KEY,
                id_pesanan INT NOT NULL,
                metode_bayar VARCHAR(20) NOT NULL,
                status_bayar VARCHAR(20) NOT NULL DEFAULT 'pending',
                tgl_bayar DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                metode_pembayaran VARCHAR(50) DEFAULT NULL,
                alamat_pengirim TEXT NULL,
                bukti_pembayaran VARCHAR(255) DEFAULT NULL,
                status_verifikasi VARCHAR(20) DEFAULT 'pending',
                no_rek VARCHAR(50) DEFAULT NULL,
                KEY id_pesanan (id_pesanan)
            )
            """
        )
        cursor.execute(
            """
            INSERT INTO tbl_pembayaran_haidar (id_pesanan, metode_bayar, status_bayar, tgl_bayar)
            SELECT p.id_pesanan,
                   CASE
                       WHEN LOWER(COALESCE(p.metode_pembayaran, '')) = 'tunai' THEN 'tunai'
                       WHEN LOWER(COALESCE(p.metode_pembayaran, '')) = 'qris' THEN 'qris'
                       ELSE 'transfer'
                   END AS metode_bayar,
                   CASE
                       WHEN LOWER(COALESCE(p.status_pesanan, '')) = %s THEN 'ditolak'
                       WHEN LOWER(COALESCE(p.status_pesanan, '')) IN (%s, 'menunggu') THEN 'pending'
                       ELSE 'sudah bayar'
                   END AS status_bayar,
                   COALESCE(p.tgl_pesan, NOW()) AS tgl_bayar
            FROM tbl_pesanan_haidar p
            LEFT JOIN tbl_pembayaran_haidar pb ON pb.id_pesanan = p.id_pesanan
            WHERE pb.id_pembayaran IS NULL
            """,
            (ORDER_STATUS_CANCELED, ORDER_STATUS_WAITING_CONFIRMATION)
        )
        db.commit()
    except Error as e:
        try:
            db.rollback()
        except Exception:
            pass
    finally:
        if cursor:
            try:
                cursor.close()
            except Exception:
                pass
        db.close()

#============================
#       Pembayaran  
#============================
def ensure_pembayaran_columns():
    """Tambahkan kolom baru untuk sistem verifikasi pembayaran jika belum ada - VERSI ROBUST"""
    db = get_db_connection()
    if db is None:
        print("ensure_pembayaran_columns: No DB connection")
        return
    
    cursor = None
    try:
        cursor = db.cursor(dictionary=True)
        

        cursor.execute("""
            SELECT TABLE_NAME 
            FROM information_schema.TABLES 
            WHERE TABLE_SCHEMA = DATABASE() 
            AND TABLE_NAME = 'tbl_pembayaran_haidar'
        """)
        table_exists = cursor.fetchone()
        if not table_exists:
            print("ensure_pembayaran_columns: Table tbl_pembayaran_haidar does not exist - create first?")
            cursor.close()
            db.close()
            return
        
        cursor.close()
        cursor = db.cursor()

        # Columns to ensure, with their definitions
        columns_needed = [
            ('metode_pembayaran', "VARCHAR(50) DEFAULT NULL AFTER metode_bayar"),
            ('alamat_pengirim', "TEXT AFTER metode_pembayaran"),
            ('bukti_pembayaran', "VARCHAR(255) DEFAULT NULL AFTER alamat_pengirim"),
            ('status_verifikasi', "VARCHAR(20) DEFAULT 'pending' AFTER bukti_pembayaran"),
            ('no_rek', "VARCHAR(50) DEFAULT NULL AFTER status_verifikasi")
        ]
        
        added_count = 0
        for col_name, col_def in columns_needed:
            # Cek apakah kolom sudah ada
            cursor.execute("""
                SELECT COLUMN_NAME 
                FROM information_schema.COLUMNS 
                WHERE TABLE_SCHEMA = DATABASE()
                  AND TABLE_NAME = 'tbl_pembayaran_haidar'
                  AND COLUMN_NAME = %s
            """, (col_name,))
            col_exists = cursor.fetchone()
            
            if not col_exists:
                alter_sql = f"ALTER TABLE tbl_pembayaran_haidar ADD COLUMN {col_name} {col_def}"
                cursor.execute(alter_sql)
                added_count += 1
                print(f"ensure_pembayaran_columns: Added column {col_name}")
            else:
                print(f"ensure_pembayaran_columns: Column {col_name} already exists")
        
        cursor.execute(
            "ALTER TABLE tbl_pembayaran_haidar MODIFY COLUMN metode_bayar VARCHAR(20) NOT NULL"
        )
        cursor.execute(
            "ALTER TABLE tbl_pembayaran_haidar MODIFY COLUMN status_bayar VARCHAR(20) NOT NULL DEFAULT 'pending'"
        )
        cursor.execute(
            "ALTER TABLE tbl_pembayaran_haidar MODIFY COLUMN status_verifikasi VARCHAR(20) DEFAULT 'pending'"
        )
        
        db.commit()
        print(f"ensure_pembayaran_columns: Successfully ensured {added_count} new columns")
        
    except Error as e:
        print(f"ensure_pembayaran_columns ERROR: {e}")
        try:
            db.rollback()
        except:
            pass
    finally:
        if cursor:
            try:
                cursor.close()
            except:
                pass
        try:
            db.close()
        except:
            pass

#============================
#       Normalisasi Status Pesanan
#============================
def ensure_order_status_schema():
    """Normalisasi skema status pesanan agar status workflow baru bisa disimpan dengan aman."""
    db = get_db_connection()
    if db is None:
        return False

    cursor = None
    try:
        cursor = db.cursor()
        cursor.execute(
            """
            ALTER TABLE tbl_pesanan_haidar
            MODIFY COLUMN status_pesanan VARCHAR(40) NOT NULL DEFAULT 'menunggu konfirmasi'
            """
        )
        cursor.execute(
            """
            UPDATE tbl_pesanan_haidar
            SET status_pesanan = %s
            WHERE LOWER(COALESCE(status_pesanan, '')) = 'menunggu'
            """,
            (ORDER_STATUS_WAITING_CONFIRMATION,)
        )
        db.commit()
        return True
    except Error as e:
        print(f"ensure_order_status_schema ERROR: {e}")
        try:
            db.rollback()
        except Exception:
            pass
        return False
    finally:
        if cursor:
            try:
                cursor.close()
            except Exception:
                pass
        try:
            db.close()
        except Exception:
            pass

#===================================
#       Pelacakan Workflow Pesanan
#===================================
def ensure_order_tracking_columns():
    """Pastikan kolom pelacakan workflow tersedia untuk laporan pengiriman dan proses."""
    db = get_db_connection()
    if db is None:
        return False

    cursor = None
    try:
        cursor = db.cursor(dictionary=True)
        needed_columns = [
            ('kurir_id', "INT NULL"),
            ('tgl_diproses', "DATETIME NULL"),
            ('tgl_siap_dikirim', "DATETIME NULL"),
            ('tgl_dikirim', "DATETIME NULL"),
            ('tgl_selesai', "DATETIME NULL"),
        ]

        for col_name, col_def in needed_columns:
            cursor.execute(
                """
                SELECT COLUMN_NAME
                FROM information_schema.COLUMNS
                WHERE TABLE_SCHEMA = DATABASE()
                  AND TABLE_NAME = 'tbl_pesanan_haidar'
                  AND COLUMN_NAME = %s
                LIMIT 1
                """,
                (col_name,)
            )
            exists = cursor.fetchone()
            if not exists:
                alter_cursor = db.cursor()
                alter_cursor.execute(f"ALTER TABLE tbl_pesanan_haidar ADD COLUMN {col_name} {col_def}")
                alter_cursor.close()

        cursor.close()
        cursor = db.cursor()
        cursor.execute(
            """
            UPDATE tbl_pesanan_haidar
            SET tgl_diproses = COALESCE(tgl_diproses, tgl_pesan)
            WHERE status_pesanan IN (%s, %s, %s, %s)
            """,
            (
                ORDER_STATUS_PROCESSING,
                ORDER_STATUS_READY_TO_SHIP,
                ORDER_STATUS_DELIVERING,
                ORDER_STATUS_DONE,
            )
        )
        cursor.execute(
            """
            UPDATE tbl_pesanan_haidar
            SET tgl_siap_dikirim = COALESCE(tgl_siap_dikirim, tgl_diproses, tgl_pesan)
            WHERE status_pesanan IN (%s, %s, %s)
            """,
            (
                ORDER_STATUS_READY_TO_SHIP,
                ORDER_STATUS_DELIVERING,
                ORDER_STATUS_DONE,
            )
        )
        cursor.execute(
            """
            UPDATE tbl_pesanan_haidar
            SET tgl_dikirim = COALESCE(tgl_dikirim, tgl_siap_dikirim, tgl_diproses, tgl_pesan)
            WHERE status_pesanan IN (%s, %s)
            """,
            (
                ORDER_STATUS_DELIVERING,
                ORDER_STATUS_DONE,
            )
        )
        cursor.execute(
            """
            UPDATE tbl_pesanan_haidar
            SET tgl_selesai = COALESCE(tgl_selesai, tgl_dikirim, tgl_siap_dikirim, tgl_diproses, tgl_pesan)
            WHERE status_pesanan = %s
            """,
            (ORDER_STATUS_DONE,)
        )
        db.commit()
        return True
    except Error as e:
        print(f"ensure_order_tracking_columns ERROR: {e}")
        try:
            db.rollback()
        except Exception:
            pass
        return False
    finally:
        if cursor:
            try:
                cursor.close()
            except Exception:
                pass
        try:
            db.close()
        except Exception:
            pass

#============================
#       Pembayaran
#============================
def upsert_order_payment(
    cursor,
    id_pesanan,
    metode_bayar,
    status_bayar='sudah bayar',
    payment_method_detail=None,
    verification_status=None
):
    """Sisipkan atau perbarui data pembayaran untuk pesanan."""
    normalized_status = str(status_bayar or '').strip().lower()
    if verification_status is None:
        verification_status = 'valid' if normalized_status in {'sudah bayar', 'paid'} else 'pending'

    cursor.execute(
        """
        SELECT id_pembayaran
        FROM tbl_pembayaran_haidar
        WHERE id_pesanan=%s
        ORDER BY id_pembayaran DESC
        LIMIT 1
        FOR UPDATE
        """,
        (id_pesanan,)
    )
    existing = cursor.fetchone()
    if existing and existing.get('id_pembayaran'):
        cursor.execute(
            """
            UPDATE tbl_pembayaran_haidar
            SET metode_bayar=%s,
                status_bayar=%s,
                metode_pembayaran=%s,
                status_verifikasi=%s,
                tgl_bayar=NOW()
            WHERE id_pembayaran=%s
            """,
            (
                metode_bayar,
                status_bayar,
                payment_method_detail,
                verification_status,
                existing['id_pembayaran']
            )
        )
    else:
        cursor.execute(
            """
            INSERT INTO tbl_pembayaran_haidar
            (id_pesanan, metode_bayar, status_bayar, tgl_bayar, metode_pembayaran, status_verifikasi)
            VALUES (%s, %s, %s, NOW(), %s, %s)
            """,
            (id_pesanan, metode_bayar, status_bayar, payment_method_detail, verification_status)
        )

#============================
#       Invoice
#============================
def make_invoice_no(id_pesanan, tgl_pesan):
    """Buat nomor invoice dari ID pesanan dan tanggal."""
    try:
        if hasattr(tgl_pesan, 'strftime'):
            date_part = tgl_pesan.strftime('%Y%m%d')
        else:
            date_part = str(tgl_pesan)[:10].replace('-', '')
    except Exception:
        date_part = '00000000'
    return f"INV-{date_part}-{id_pesanan:06d}"


def normalize_foto_filename(raw_value):
    """Normalisasi nama file foto hanya ke basename (aman)."""
    if not raw_value:
        return raw_value
    safe = str(raw_value).replace('\\', '/')
    return os.path.basename(safe)


def is_allowed_image(filename):
    """Cek apakah ekstensi file gambar diperbolehkan."""
    if not filename or '.' not in filename:
        return False
    ext = filename.rsplit('.', 1)[1].lower()
    return ext in ALLOWED_IMAGE_EXTENSIONS

"""Kurangi stok menu dan tandai menu sebagai habis stok ketika stoknya mencapai nol."""
def update_menu_stock_after_sale(cursor, id_menu, jumlah):
    cursor.execute(
        """
        UPDATE tbl_menu_haidar
        SET stok = CASE
                WHEN stok IS NULL THEN NULL
                ELSE stok - %s
            END,
            status = CASE
                WHEN stok IS NULL THEN status
                WHEN stok - %s <= 0 THEN 'habis'
                ELSE status
            END
        WHERE id_menu = %s
        """,
        (jumlah, jumlah, id_menu)
    )

#============================
#       Menu Admin:Stok
#============================
def annotate_menu_stock(rows):
    """Tambahkan flag bantu stok untuk tampilan menu admin."""
    annotated_rows = rows or []
    for row in annotated_rows:
        stok_value = row.get('stok')
        try:
            stok_value = int(stok_value) if stok_value is not None else None
        except (TypeError, ValueError):
            stok_value = None

        status_value = str(row.get('status') or '').strip().lower()
        is_out_of_stock = status_value == 'habis' or (stok_value is not None and stok_value <= 0)
        is_low_stock = (
            not is_out_of_stock
            and stok_value is not None
            and 0 < stok_value <= 5
        )

        row['is_out_of_stock'] = is_out_of_stock
        row['is_low_stock'] = is_low_stock
    return annotated_rows


def ensure_menu_columns():
    """Pastikan kolom deskripsi dan foto ada pada tabel menu."""
    db = get_db_connection()
    if db is None:
        return
    try:
        cursor = db.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT COLUMN_NAME
            FROM information_schema.COLUMNS
            WHERE TABLE_SCHEMA = DATABASE()
              AND TABLE_NAME = 'tbl_menu_haidar'
              AND COLUMN_NAME IN ('deskripsi', 'foto')
            """
        )
        existing = {row['COLUMN_NAME'] for row in cursor.fetchall()}
        cursor.close()

        alter_stmts = []
        if 'deskripsi' not in existing:
            alter_stmts.append("ALTER TABLE tbl_menu_haidar ADD COLUMN deskripsi TEXT NULL")
        if 'foto' not in existing:
            alter_stmts.append("ALTER TABLE tbl_menu_haidar ADD COLUMN foto VARCHAR(255) NULL")

        if alter_stmts:
            cursor = db.cursor()
            for stmt in alter_stmts:
                cursor.execute(stmt)
            db.commit()
            cursor.close()
        db.close()
    except Error:
        try:
            db.rollback()
            cursor.close()
            db.close()
        except Exception:
            pass


def ensure_menu_kategori_fk_cascade():
    """Pastikan relasi foreign key menu-ke-kategori memakai penghapusan CASCADE."""
    db = get_db_connection()
    if db is None:
        return

    cursor = None
    try:
        cursor = db.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT rc.CONSTRAINT_NAME, rc.DELETE_RULE
            FROM information_schema.REFERENTIAL_CONSTRAINTS rc
            JOIN information_schema.KEY_COLUMN_USAGE kcu
              ON rc.CONSTRAINT_SCHEMA = kcu.TABLE_SCHEMA
             AND rc.TABLE_NAME = kcu.TABLE_NAME
             AND rc.CONSTRAINT_NAME = kcu.CONSTRAINT_NAME
            WHERE rc.CONSTRAINT_SCHEMA = DATABASE()
              AND rc.TABLE_NAME = 'tbl_menu_haidar'
              AND rc.REFERENCED_TABLE_NAME = 'tbl_kategori_haidar'
              AND kcu.COLUMN_NAME = 'id_kategori'
            LIMIT 1
            """
        )
        fk_row = cursor.fetchone()
        cursor.close()
        cursor = None

        if fk_row and fk_row.get('DELETE_RULE') == 'CASCADE':
            db.close()
            return

        cursor = db.cursor()
        if fk_row and fk_row.get('CONSTRAINT_NAME'):
            fk_name = fk_row['CONSTRAINT_NAME'].replace('`', '')
            cursor.execute(f"ALTER TABLE tbl_menu_haidar DROP FOREIGN KEY `{fk_name}`")

        cursor.execute(
            """
            ALTER TABLE tbl_menu_haidar
            ADD CONSTRAINT fk_menu_kategori
            FOREIGN KEY (id_kategori)
            REFERENCES tbl_kategori_haidar(id_kategori)
            ON DELETE CASCADE
            ON UPDATE CASCADE
            """
        )
        db.commit()
    except Error as e:
        print('Error memastikan FK kategori-menu CASCADE:', e)
        try:
            db.rollback()
        except Exception:
            pass
    finally:
        if cursor:
            try:
                cursor.close()
            except Exception:
                pass
        db.close()


# =============================
#       Login
# =============================

@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = (request.form.get('username') or '').strip()
        password = request.form.get('password')
        
        if not username or not password:
            flash("Username dan password harus diisi")
            return redirect(url_for('login'))

        db = get_db_connection()
        if db is None:
            return "Database tidak bisa diakses"

        try:
            cursor = db.cursor(dictionary=True)
            query = """
                SELECT * FROM tbl_user_haidar
                WHERE username = %s
            """
            cursor.execute(query, (username,))
            user = cursor.fetchone()
            if user:
                stored_password = user.get('password', '')
                password_ok = False
                if stored_password:
                    if stored_password.startswith(('pbkdf2:', 'scrypt:')):
                        try:
                            password_ok = check_password_hash(stored_password, password)
                        except ValueError:
                            password_ok = False
                            cursor.close()
                            db.close()
                            flash(
                                "Password hash di database tidak valid/terpotong. "
                                f"Ubah kolom password minimal VARCHAR({PASSWORD_MIN_COLUMN_LEN})"
                            )
                            return redirect(url_for('login'))
                    else:
                        password_ok = stored_password == password
                        if password_ok:
                            new_hash = generate_password_hash(password)
                            max_len = get_password_column_length()
                            if max_len is not None and len(new_hash) > max_len:
                                cursor.close()
                                db.close()
                                flash(
                                    f"Kolom password di database terlalu pendek (maks {max_len}). "
                                    "Ubah jadi VARCHAR(255) lalu coba lagi."
                                )
                                return redirect(url_for('login'))
                            cursor.execute(
                                "UPDATE tbl_user_haidar SET password=%s WHERE id_user=%s",
                                (new_hash, user['id_user'])
                            )
                            db.commit()
                if not password_ok:
                    cursor.close()
                    db.close()
                    flash("Username atau password salah")
                    return redirect(url_for('login'))

                session['user_id'] = user['id_user']
                session['nama'] = user['nama']
                session['role'] = user['role']
                if user['role'] == 'kurir':
                    session['status_kurir'] = user.get('status_kurir', 'tersedia')
                session['alamat'] = user.get('alamat') or ''
                session['telp'] = user.get('telp') or ''
                session.permanent = True
                cursor.close()
                db.close()
                record_login_activity(user)

                if user['role'] == 'admin':
                    return redirect(url_for('dashboard'))
                elif user['role'] == 'kasir':
                    return redirect(url_for('dashboard_kasir'))
                elif user['role'] == 'kurir':
                    return redirect(url_for('dashboard_kurir'))
                else:
                    return redirect(url_for('dashboard'))
            else:
                cursor.close()
                db.close()
                flash("Username atau password salah")
                return redirect(url_for('login'))

        except Error as e:
            return f"Error database: {e}"

    return render_template('login.html', recent_users=get_recent_users())

# ==========================
# REGISTER
# ==========================
@app.route('/register', methods=['GET', 'POST'])
def register():
    ensure_user_contact_columns()

    if request.method == 'GET':
        return render_template('register.html')

    if request.method == 'POST':
        username = (request.form.get('username') or '').strip()
        password = request.form.get('password')
        nama = (request.form.get('nama') or '').strip()
        alamat = (request.form.get('alamat') or '').strip()
        telp = (request.form.get('telp') or '').strip()
        selected_role = 'pembeli'

        if not username or not password:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return jsonify({'ok': False, 'message': 'Username dan password harus diisi'}), 400
            flash('Username dan password harus diisi')
            return redirect(url_for('login'))

        if not alamat:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return jsonify({'ok': False, 'message': 'Alamat wajib diisi'}), 400
            flash('Alamat wajib diisi')
            return redirect(url_for('login'))

        if not telp or not telp.isdigit() or len(telp) < 10:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return jsonify({'ok': False, 'message': 'Nomor telepon wajib diisi (minimal 10 angka)'}), 400
            flash('Nomor telepon wajib diisi (minimal 10 angka)')
            return redirect(url_for('login'))

        db = get_db_connection()
        if db is None:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return jsonify({'ok': False, 'message': 'Database tidak bisa diakses'}), 500
            flash('Database tidak bisa diakses')
            return redirect(url_for('login'))

        try:
            cursor = db.cursor(dictionary=True)
            cursor.execute("SELECT id_user FROM tbl_user_haidar WHERE username=%s LIMIT 1", (username,))
            existing = cursor.fetchone()
            if existing:
                cursor.close()
                db.close()
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return jsonify({'ok': False, 'message': 'Username sudah terdaftar'}), 409
                flash('Username sudah terdaftar')
                return redirect(url_for('login'))

            hashed_password = generate_password_hash(password)
            max_len = get_password_column_length()
            if max_len is not None and len(hashed_password) > max_len:
                message = (
                    f"Registrasi gagal: kolom password terlalu pendek (maks {max_len}). "
                    "Ubah kolom jadi VARCHAR(255)."
                )
                cursor.close()
                db.close()
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return jsonify({'ok': False, 'message': message}), 500
                flash(message)
                return redirect(url_for('login'))
            final_nama = nama if nama else username
            cursor.execute(
                """
                    INSERT INTO tbl_user_haidar (username, password, nama, role, alamat, telp)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (username, hashed_password, final_nama, selected_role, alamat, telp)
            )
            db.commit()
            cursor.close()
            db.close()
            success_message = 'Registrasi berhasil. Akun dibuat sebagai pembeli.'
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return jsonify(
                    {
                        'ok': True,
                        'message': success_message,
                        'user': {
                            'username': username,
                            'nama': final_nama
                        }
                    }
                )
            flash(success_message)
            return redirect(url_for('login'))
        except Error as e:
            try:
                db.rollback()
            except Exception:
                pass
            cursor.close()
            db.close()
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return jsonify({'ok': False, 'message': f'Gagal registrasi: {e}'}), 500
            flash(f'Gagal registrasi: {e}')
            return redirect(url_for('login'))


# =====================================================
# MENU & ORDERING ROUTES
# =====================================================

@app.route('/menu')
def menu():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    ensure_menu_columns()
    db = get_db_connection()
    if db is None:
        return "Database tidak bisa diakses"

    try:
        cursor = db.cursor(dictionary=True)
        menu_summary = None
        out_of_stock_menus = None
        menu_filters = None
        report_identity = None
        report_signature = None

        role = (session.get('role') or '').strip().lower()

    # ============================
    # ADMIN: FILTER MENU (GET args)
    # ============================
        if role == 'admin':
            q = (request.args.get('q') or '').strip()
            id_kategori = (request.args.get('id_kategori') or '').strip()
            status_filter = (request.args.get('status') or 'all').strip().lower()

            # kategori untuk dropdown
            cursor.execute(
                "SELECT id_kategori, nama_kategori FROM tbl_kategori_haidar ORDER BY nama_kategori ASC"
            )
            kategori = cursor.fetchall()

            where_clauses = ["1=1"]
            params = []

            if id_kategori:
                try:
                    where_clauses.append("m.id_kategori=%s")
                    params.append(int(id_kategori))
                except ValueError:
                    pass

            # status filter: tersedia, habis, menipis (1-5), out (habis atau stok 0)
            # Gunakan LOWER(TRIM()) agar cocok walau kapitalisasi/spasi di DB berbeda.
            if status_filter in {'tersedia', 'habis'}:
                where_clauses.append("LOWER(COALESCE(TRIM(m.status),''))=%s")
                params.append(status_filter)
            elif status_filter == 'menipis':
                where_clauses.append("(m.stok IS NOT NULL AND m.stok BETWEEN 1 AND 5)")
            elif status_filter == 'out':
                where_clauses.append("(LOWER(COALESCE(TRIM(m.status),''))='habis' OR (m.stok IS NOT NULL AND m.stok <= 0))")

            if q:
                q_like = f"%{q.lower()}%"
                where_clauses.append(
                    "(LOWER(m.nama_menu) LIKE %s OR LOWER(COALESCE(m.deskripsi,'')) LIKE %s OR LOWER(COALESCE(k.nama_kategori,'')) LIKE %s)"
                )
                params.extend([q_like, q_like, q_like])

            where_sql = " AND ".join(where_clauses)

            query = f"""
                SELECT m.*, k.nama_kategori
                FROM tbl_menu_haidar m
                LEFT JOIN tbl_kategori_haidar k ON m.id_kategori = k.id_kategori
                WHERE {where_sql}
                ORDER BY m.id_menu DESC
            """
            cursor.execute(query, tuple(params))
            menu = cursor.fetchall()

            # annotate helper flags (out/low)
            annotate_menu_stock(menu)
            out_of_stock_menus = [item for item in menu if item.get('is_out_of_stock')]

            menu_summary = {
                'total_menu': len(menu),
                'tersedia': sum(1 for item in menu if not item.get('is_out_of_stock')),
                'habis': len(out_of_stock_menus),
                'stok_menipis': sum(1 for item in menu if item.get('is_low_stock')),
            }

            # build filter label (for print)
            parts = []
            if q:
                parts.append(f'Pencarian: "{q}"')
            if id_kategori:
                try:
                    parts.append(
                        "Kategori: " + next((k['nama_kategori'] for k in kategori if str(k['id_kategori']) == str(id_kategori)), '-')
                    )
                except Exception:
                    pass
            if status_filter and status_filter != 'all':
                pretty = status_filter.capitalize()
                if status_filter == 'menipis':
                    pretty = 'Stok Menipis (1-5)'
                elif status_filter == 'out':
                    pretty = 'Stok Habis/Out'
                parts.append(f'Status: {pretty}')

            label = 'Semua menu' if not parts else ' / '.join(parts)

            menu_filters = {
                'q': q,
                'id_kategori': id_kategori,
                'status': status_filter,
                'label': label,
            }

            report_signature = {
                'created_by': session.get('nama') or 'Petugas',
                'role_label': ROLE_LABELS.get(session.get('role'), 'Petugas'),
                'generated_on': format_date_indonesian(date.today()),
            }
            report_identity = {
                'title': 'Master Data Menu',
                'store_name': 'Idarlicious Food',
                'store_caption': 'Daftar menu, stok, dan status. Data mengikuti filter yang dipilih.',
                'logo_path': 'branding/idarlicious-report-logo.jpeg',
                'period_label': menu_filters.get('label') or 'Semua menu',
                'from_label': '-',
                'to_label': '-',
            }

        else:
            # ============================
            # BUYER: MENU AVAILABLE ONLY
            # ============================
            query = """
                SELECT m.*, k.nama_kategori
                FROM tbl_menu_haidar m
                LEFT JOIN tbl_kategori_haidar k ON m.id_kategori = k.id_kategori
                WHERE m.status='tersedia' AND (m.stok IS NULL OR m.stok > 0)
            """
            cursor.execute(query)
            menu = cursor.fetchall()
            kategori = None

        for row in menu:
            row['foto'] = normalize_foto_filename(row.get('foto'))

        cursor.close()
        db.close()

        return render_template(
            'menu.html',
            menu=menu,
            kategori=kategori,
            nama=session['nama'],
            menu_summary=menu_summary,
            out_of_stock_menus=out_of_stock_menus,
            menu_filters=menu_filters,
            report_identity=report_identity,
            report_signature=report_signature
        )

    except Error as e:
        return f"Error database: {e}"

# =====================================================
# ORDERING ROUTES
# =====================================================
@app.route('/pesan', methods=['POST','GET'])
def pesan():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    ensure_menu_columns()
    ensure_pesanan_payment_column()
    ensure_order_status_schema()
    ensure_pembayaran_table()
    ensure_pembayaran_columns()
    ensure_order_ongkir_column()
    ensure_order_type_column()
    if request.method == 'GET':
        db = get_db_connection()
        if db is None:
            return "Database tidak bisa diakses"

        try:
            cursor = db.cursor(dictionary=True)
            query = """
                SELECT m.*, k.nama_kategori
                FROM tbl_menu_haidar m
                LEFT JOIN tbl_kategori_haidar k ON m.id_kategori = k.id_kategori
                WHERE m.status='tersedia' AND (m.stok IS NULL OR m.stok > 0)
            """
            cursor.execute(query)
            menu = cursor.fetchall()
            for row in menu:
                row['foto'] = normalize_foto_filename(row.get('foto'))
            cursor.close()
            db.close()
            return render_template('pesan.html', menu=menu, nama=session['nama'])
        except Error as e:
            return f"Error database: {e}"

    id_menus = request.form.getlist('id_menu')
    metode_pembayaran_form = request.form.get('metode_pembayaran')
    metode_pembayaran_order, metode_bayar_tabel = normalize_payment_methods(metode_pembayaran_form)

    # Backward compatibility for old single-order form.
    if not id_menus:
        single_id = request.form.get('id_menu')
        single_j = request.form.get('jumlah')
        if single_id and single_j:
            try:
                items = [(int(single_id), int(single_j))]
            except ValueError:
                flash('Data pesanan tidak valid')
                return redirect(url_for('menu'))
        else:
            flash("Pilih minimal satu menu untuk dipesan")
            return redirect(url_for('menu'))
    else:
        # Only selected checkbox IDs are counted; duplicate IDs are merged.
        qty_by_menu = {}
        try:
            for raw_id in id_menus:
                menu_id = int(raw_id)
                qty_raw = request.form.get(f'jumlah_{menu_id}', '0')
                qty = int(qty_raw)
                if qty <= 0:
                    continue
                qty_by_menu[menu_id] = qty_by_menu.get(menu_id, 0) + qty
        except ValueError:
            flash('Data pesanan tidak valid')
            return redirect(url_for('menu'))

        if not qty_by_menu:
            flash('Jumlah pesanan harus lebih dari 0')
            return redirect(url_for('menu'))

        items = list(qty_by_menu.items())

    db = get_db_connection()
    if db is None:
        return "Database tidak bisa diakses"

    try:
        cursor = db.cursor(dictionary=True)
        db.start_transaction()
        created_by_kasir = session.get('role') == 'kasir'

        total = 0
        menu_rows = []
        for id_menu, jumlah in items:
            cursor.execute("SELECT id_menu, nama_menu, harga, stok, status FROM tbl_menu_haidar WHERE id_menu=%s FOR UPDATE", (id_menu,))
            m = cursor.fetchone()
            if not m:
                db.rollback()
                cursor.close()
                db.close()
                flash(f"Menu dengan id {id_menu} tidak ditemukan")
                return redirect(url_for('menu'))

            if m.get('status') != 'tersedia':
                db.rollback()
                cursor.close()
                db.close()
                flash(f"Menu '{m.get('nama_menu')}' tidak tersedia")
                return redirect(url_for('menu'))

            stok = m.get('stok')
            if stok is not None and stok < jumlah:
                db.rollback()
                cursor.close()
                db.close()
                flash(f"Stok untuk '{m.get('nama_menu')}' tidak mencukupi")
                return redirect(url_for('menu'))

            harga = m.get('harga')
            subtotal = harga * jumlah
            total += subtotal
            menu_rows.append((id_menu, jumlah, harga))

        # Ambil tipe pesanan
        tipe_pesanan = (request.form.get('tipe_pesanan') or 'delivery').strip().lower()

        # Ambil ongkir (0 untuk pickup)
        ongkir = 0
        if tipe_pesanan == 'delivery':
            ongkir_raw = (request.form.get('ongkir') or '0').strip()
            try:
                ongkir = int(ongkir_raw)
            except ValueError:
                ongkir = 0

        # Tambahkan ongkir ke total
        total += ongkir

        # Cek apakah ini alur verifikasi pembayaran yang baru (memiliki upload file)
        bukti_file = request.files.get('bukti_pembayaran')
        alamat_pengirim = normalize_shipping_address(
            pick_last_non_empty(request.form.getlist('alamat_pengirim'))
        )
        payment_method_detailed = (
            request.form.get('metode_pembayaran_detail') or metode_pembayaran_order or ''
        ).strip().lower()
        no_rek = (request.form.get('no_rek') or '').strip() or None
        
        # DEBUG: Log payment flow for QRIS delivery
        print(f"[DEBUG PESAN] metode_pembayaran={metode_pembayaran_order}, tipe_pesanan={tipe_pesanan}")
        print(f"[DEBUG PESAN] bukti_file present={bukti_file is not None}, filename={bukti_file.filename if bukti_file else 'None'}")
        print(f"[DEBUG PESAN] payment_method_detailed={payment_method_detailed}")
        
        # If file upload is present, or this is a delivery order, it needs cashier review.
        is_new_payment_flow = bukti_file and bukti_file.filename
        requires_cashier_verification = (is_new_payment_flow or tipe_pesanan == 'delivery') and not created_by_kasir
        bukti_filename = None
        print(f"[DEBUG PESAN] is_new_payment_flow={is_new_payment_flow}, requires_cashier_verification={requires_cashier_verification}")
        
        if is_new_payment_flow:
            if tipe_pesanan == 'delivery' and not alamat_pengirim:
                db.rollback()
                cursor.close()
                db.close()
                flash('Alamat pengiriman harus diisi')
                return redirect(url_for('menu'))

            if payment_method_detailed == 'transfer' and not no_rek:
                db.rollback()
                cursor.close()
                db.close()
                flash('Nomor rekening pengirim harus diisi untuk pembayaran transfer')
                return redirect(url_for('menu'))

            if tipe_pesanan == 'pickup':
                alamat_pengirim = None

            # Save bukti file
            if not is_allowed_image(bukti_file.filename):
                db.rollback()
                cursor.close()
                db.close()
                flash('Format bukti harus jpg, jpeg, png, atau webp')
                return redirect(url_for('menu'))
            
            # Save proof in uploads so cashier/admin templates can open it directly.
            bukti_dir = os.path.join(app.root_path, 'static', 'uploads')
            os.makedirs(bukti_dir, exist_ok=True)
            
            # Buat nama file unik
            original_name = secure_filename(bukti_file.filename)
            ext = original_name.rsplit('.', 1)[1].lower() if '.' in original_name else 'jpg'
            bukti_filename = f"bukti_{int(time.time())}_{uuid.uuid4().hex[:8]}.{ext}"
            save_path = os.path.join(bukti_dir, bukti_filename)
            print(f"[DEBUG PESAN] Saving bukti to {save_path}, filename={bukti_filename}")
            bukti_file.save(save_path)
            print(f"[DEBUG PESAN] Bukti saved successfully")

        cursor.execute("SELECT COALESCE(MAX(id_pesanan), 0) + 1 AS next_id FROM tbl_pesanan_haidar")
        next_id = cursor.fetchone()['next_id']
        cursor.execute(f"ALTER TABLE tbl_pesanan_haidar AUTO_INCREMENT = {int(next_id)}")
        
        # Offline cashier orders are paid on the spot and go straight to processing.
        order_status = ORDER_STATUS_WAITING_CONFIRMATION if requires_cashier_verification else ORDER_STATUS_PROCESSING
        
        cursor.execute(
            """
                INSERT INTO tbl_pesanan_haidar (id_user, tgl_pesan, total_harga, ongkir, metode_pembayaran, status_pesanan, tipe_pesanan)
                VALUES (%s, NOW(), %s, %s, %s, %s, %s)
            """,
            (session['user_id'], total, ongkir, metode_pembayaran_order, order_status, tipe_pesanan)
        )
        cursor.execute("SELECT LAST_INSERT_ID() as id")
        res = cursor.fetchone()
        id_pesanan = res['id'] if res else None
        if not id_pesanan:
            db.rollback()
            cursor.close()
            db.close()
            flash('Gagal membuat pesanan (ID tidak ter-generate)')
            return redirect(url_for('menu'))


        for id_menu, jumlah, harga in menu_rows:
            cursor.execute("INSERT INTO tbl_detail_pesanan_haidar (id_pesanan, id_menu, jumlah, harga) VALUES (%s, %s, %s, %s)", (id_pesanan, id_menu, jumlah, harga))
            update_menu_stock_after_sale(cursor, id_menu, jumlah)

        # Handle payment record
        if requires_cashier_verification:
            # New payment verification flow
            payment_status = 'pending'
            payment_bayar = 'pending'
            
            print(f"[DEBUG PESAN] Inserting payment record: id_pesanan={id_pesanan}, metode_bayar={metode_bayar_tabel}, payment_method_detailed={payment_method_detailed}, bukti_filename={bukti_filename}")
            cursor.execute(
                """
                    INSERT INTO tbl_pembayaran_haidar 
                    (id_pesanan, metode_bayar, status_bayar, metode_pembayaran, alamat_pengirim, bukti_pembayaran, status_verifikasi, no_rek, tgl_bayar)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, NOW())
                """,
                (id_pesanan, metode_bayar_tabel, payment_bayar, payment_method_detailed, alamat_pengirim, bukti_filename, payment_status, no_rek)
            )
            print(f"[DEBUG PESAN] Payment record inserted successfully")
        else:
            # Offline/direct flow is immediately valid and processed.
            upsert_order_payment(
                cursor,
                id_pesanan,
                metode_bayar_tabel,
                'sudah bayar',
                payment_method_detailed,
                'valid'
            )

        db.commit()
        cursor.close()
        db.close()

        if requires_cashier_verification:
            flash("Pesanan berhasil dibuat. Status sekarang menunggu konfirmasi kasir.")
            return redirect(url_for('dashboard'))
        else:
            if created_by_kasir:
                flash(
                    f"Pesanan offline berhasil dibuat dengan metode {metode_pembayaran_order.upper()} "
                    "dan langsung diproses tanpa verifikasi ulang."
                )
                return redirect(url_for('dashboard_kasir'))
            flash(f"Pesanan berhasil dibuat dengan metode {metode_pembayaran_order.upper()} dan langsung diproses")
            return redirect(url_for('dashboard'))

    except Error as e:
        try:
            db.rollback()
        except Exception:
            pass
        cursor.close()
        db.close()
        return f"Error database: {e}"


@app.route('/hitung_ongkir', methods=['POST'])
def route_hitung_ongkir():
    """Endpoint untuk menghitung ongkir dari alamat."""
    if 'user_id' not in session:
        return jsonify({'ok': False, 'message': 'Silakan login dulu'}), 401
    
    alamat = (request.form.get('alamat') or '').strip()
    
    if not alamat:
        return jsonify({'ok': False, 'message': 'Alamat tidak boleh kosong'}), 400
    
    result = hitung_ongkir(alamat)
    return jsonify({
        'ok': True,
        'jarak': result['jarak'],
        'ongkir': result['ongkir'],
        'ongkir_formatted': f"Rp {result['ongkir']:,}"
    })


# =====================================================
# DASHBOARD ADMIN & BUYER
# =====================================================

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    ensure_pesanan_payment_column()
    ensure_order_status_schema()
    ensure_pembayaran_table()
    ensure_pembayaran_columns()
    if not ensure_order_ongkir_column():
        return "Database tidak bisa diakses"
    db = get_db_connection()
    if db is None:
        return "Database tidak bisa diakses"

    try:
        cursor = db.cursor(dictionary=True)
        query = """
            SELECT k.id_kategori, k.nama_kategori, COUNT(m.id_menu) as jumlah_menu
            FROM tbl_kategori_haidar k
            LEFT JOIN tbl_menu_haidar m ON k.id_kategori = m.id_kategori AND m.status='tersedia'
            GROUP BY k.id_kategori, k.nama_kategori
        """
        cursor.execute(query)
        kategori = cursor.fetchall()

        menus_admin = None
        orders_admin = None
        buyer_menu = None
        buyer_orders = None
        pickup_ready_orders = None
        ulasan_admin = None
        if session.get('role') == 'admin':
            ensure_ulasan_table()
            cursor.execute("SELECT COUNT(*) AS total_menu FROM tbl_menu_haidar")
            total_menu_row = cursor.fetchone()
            total_menu = total_menu_row.get('total_menu', 0) if total_menu_row else 0
            cursor.execute("SELECT m.*, k.nama_kategori FROM tbl_menu_haidar m LEFT JOIN tbl_kategori_haidar k ON m.id_kategori=k.id_kategori ORDER BY m.id_menu DESC LIMIT 12")
            menus_admin = cursor.fetchall()
            cursor.execute(
                """
                    SELECT p.id_pesanan, p.tgl_pesan, p.total_harga, p.status_pesanan,
                           p.metode_pembayaran, pay.metode_bayar, pay.status_bayar,
                           pay.status_verifikasi,
                           u.nama AS nama_user
                    FROM tbl_pesanan_haidar p
                    JOIN tbl_user_haidar u ON p.id_user = u.id_user
                    LEFT JOIN (
                        SELECT pb.id_pesanan, pb.metode_bayar, pb.status_bayar, pb.status_verifikasi
                        FROM tbl_pembayaran_haidar pb
                        JOIN (
                            SELECT id_pesanan, MAX(id_pembayaran) AS max_id
                            FROM tbl_pembayaran_haidar
                            GROUP BY id_pesanan
                        ) pbl ON pbl.max_id = pb.id_pembayaran
                    ) pay ON pay.id_pesanan = p.id_pesanan
                    ORDER BY p.tgl_pesan DESC, p.id_pesanan DESC
                    LIMIT 20
                """
            )
            orders_admin = cursor.fetchall()
            cursor.execute(
                """
                    SELECT ul.id_ulasan, ul.id_pesanan, ul.rating, ul.ulasan, ul.tgl_ulasan,
                           u.nama AS nama_user, m.nama_menu
                    FROM tbl_ulasan_haidar ul
                    JOIN tbl_user_haidar u ON ul.id_user = u.id_user
                    JOIN tbl_menu_haidar m ON ul.id_menu = m.id_menu
                    ORDER BY ul.tgl_ulasan DESC, ul.id_ulasan DESC
                    LIMIT 20
                """
            )
            ulasan_admin = cursor.fetchall()
            today_date = date.today()
            total_penjualan = 0
            total_transaksi = 0
            today_penjualan = 0
            today_transaksi = 0
            for order in orders_admin:
                total_harga = order.get('total_harga') or 0
                total_transaksi += 1
                if (order.get('status_bayar') or '').strip().lower() == 'sudah bayar':
                    total_penjualan += total_harga

                tgl_pesan = order.get('tgl_pesan')
                order_date = None
                if tgl_pesan is not None:
                    if hasattr(tgl_pesan, 'date'):
                        order_date = tgl_pesan.date()
                    elif isinstance(tgl_pesan, str):
                        order_date = tgl_pesan[:10]
                if order_date == today_date or order_date == today_date.isoformat():
                    today_transaksi += 1
                    if (order.get('status_bayar') or '').strip().lower() == 'sudah bayar':
                        today_penjualan += total_harga

            admin_stats = {
                'total_penjualan': total_penjualan,
                'total_transaksi': total_transaksi,
                'today_penjualan': today_penjualan,
                'today_transaksi': today_transaksi,
                'total_menu': total_menu,
                'total_kategori': len(kategori),
            }
        else:
            admin_stats = None
            cursor.execute(
                """
                    SELECT m.id_menu, m.nama_menu, m.deskripsi, m.harga, m.stok, m.foto,
                           k.nama_kategori
                    FROM tbl_menu_haidar m
                    LEFT JOIN tbl_kategori_haidar k ON m.id_kategori = k.id_kategori
                    WHERE m.status='tersedia' AND (m.stok IS NULL OR m.stok > 0)
                    ORDER BY m.id_menu DESC
                """
            )
            buyer_menu = cursor.fetchall()
            for item in buyer_menu:
                item['foto'] = normalize_foto_filename(item.get('foto'))

            cursor.execute(
                """
                    SELECT p.id_pesanan, p.tgl_pesan, p.total_harga, p.ongkir, p.status_pesanan,
                           p.metode_pembayaran, pay.metode_bayar, pay.status_bayar,
                           pay.status_verifikasi,
                           GROUP_CONCAT(CONCAT(m.nama_menu, ' x', d.jumlah) ORDER BY d.id_menu SEPARATOR ', ') AS ringkasan_item
                    FROM tbl_pesanan_haidar p
                    JOIN tbl_detail_pesanan_haidar d ON p.id_pesanan = d.id_pesanan
                    JOIN tbl_menu_haidar m ON d.id_menu = m.id_menu
                    LEFT JOIN (
                        SELECT pb.id_pesanan, pb.metode_bayar, pb.status_bayar, pb.status_verifikasi
                        FROM tbl_pembayaran_haidar pb
                        JOIN (
                            SELECT id_pesanan, MAX(id_pembayaran) AS max_id
                            FROM tbl_pembayaran_haidar
                            GROUP BY id_pesanan
                        ) pbl ON pbl.max_id = pb.id_pembayaran
                    ) pay ON pay.id_pesanan = p.id_pesanan
                    WHERE p.id_user = %s
                    GROUP BY p.id_pesanan, p.tgl_pesan, p.total_harga, p.ongkir, p.status_pesanan,
                             p.metode_pembayaran, pay.metode_bayar, pay.status_bayar, pay.status_verifikasi
                    ORDER BY p.tgl_pesan DESC, p.id_pesanan DESC
                    LIMIT 8
                """,
                (session['user_id'],)
            )
            buyer_orders = cursor.fetchall()

            cookie_key = f"pickup_notif_seen_ids_{session['user_id']}"
            cookie_value = request.cookies.get(cookie_key, '')
            seen_pickup_ids = []
            if cookie_value:
                seen_pickup_ids = [int(i) for i in cookie_value.split(',') if i.strip().isdigit()]
            if not seen_pickup_ids:
                seen_pickup_ids = session.get('pickup_notif_seen_ids', [])

            ready_pickup_orders = [
                p for p in buyer_orders
                if (p.get('status_pesanan') or '').strip().lower() == ORDER_STATUS_READY_TO_PICKUP
            ]
            new_pickup_orders = [
                p for p in ready_pickup_orders
                if p.get('id_pesanan') not in seen_pickup_ids
            ]
            if new_pickup_orders:
                seen_pickup_ids = list({*seen_pickup_ids, *[p.get('id_pesanan') for p in new_pickup_orders]})
            session['pickup_notif_seen_ids'] = seen_pickup_ids
            pickup_ready_orders = new_pickup_orders

        cursor.close()
        db.close()

        response = make_response(render_template(
            'dashboard.html',
            kategori=kategori,
            menus_admin=menus_admin,
            orders_admin=orders_admin,
            buyer_menu=buyer_menu,
            buyer_orders=buyer_orders,
            pickup_ready_orders=pickup_ready_orders,
            ulasan_admin=ulasan_admin,
            admin_stats=admin_stats,
            nama=session['nama']
        ))
        if session.get('role') == 'pembeli':
            response.set_cookie(
                cookie_key,
                ','.join(str(i) for i in seen_pickup_ids),
                max_age=30*24*60*60,
                httponly=True,
                samesite='Lax'
            )
        return response

    except Error as e:
        return f"Error database: {e}"


# =====================================================
# ADMIN: CATEGORY MANAGEMENT
# =====================================================

@app.route('/admin/kategori')
def admin_kategori_page():
    if 'user_id' not in session or session.get('role') != 'admin':
        flash('Akses ditolak')
        return redirect(url_for('login'))

    db = get_db_connection()
    if db is None:
        return "Database tidak bisa diakses"

    try:
        cursor = db.cursor(dictionary=True)
        cursor.execute(
            """
                SELECT k.id_kategori, k.nama_kategori, COUNT(m.id_menu) AS jumlah_menu
                FROM tbl_kategori_haidar k
                LEFT JOIN tbl_menu_haidar m ON k.id_kategori = m.id_kategori
                GROUP BY k.id_kategori, k.nama_kategori
                ORDER BY k.id_kategori DESC
            """
        )
        kategori = cursor.fetchall()
        cursor.close()
        db.close()
        return render_template('admin_kategori.html', kategori=kategori, nama=session['nama'])
    except Error as e:
        return f"Error database: {e}"


# ---- ROUTE: ADMIN ORDER PAGE ----#
@app.route('/admin/pesanan')
def admin_pesanan_page():
    if 'user_id' not in session or session.get('role') != 'admin':
        flash('Akses ditolak')
        return redirect(url_for('login'))

    ensure_pesanan_payment_column()
    ensure_order_status_schema()
    ensure_pembayaran_table()
    ensure_pembayaran_columns()
    ensure_delivery_status_column()
    db = get_db_connection()
    if db is None:
        return "Database tidak bisa diakses"

    try:
        cursor = db.cursor(dictionary=True)
        cursor.execute(
            """
                SELECT p.id_pesanan, p.tgl_pesan, p.total_harga, p.status_pesanan,
                       p.metode_pembayaran, p.status_pengiriman,
                       pay.metode_bayar, pay.status_bayar,
                       pay.status_verifikasi, pay.alamat_pengirim,
                       u.nama AS nama_user
                FROM tbl_pesanan_haidar p
                JOIN tbl_user_haidar u ON p.id_user = u.id_user
                LEFT JOIN (
                    SELECT pb.id_pesanan, pb.metode_bayar, pb.status_bayar,
                           pb.status_verifikasi, pb.alamat_pengirim
                    FROM tbl_pembayaran_haidar pb
                    JOIN (
                        SELECT id_pesanan, MAX(id_pembayaran) AS max_id
                        FROM tbl_pembayaran_haidar
                        GROUP BY id_pesanan
                    ) pbl ON pbl.max_id = pb.id_pembayaran
                ) pay ON pay.id_pesanan = p.id_pesanan
                ORDER BY p.tgl_pesan DESC, p.id_pesanan DESC
                LIMIT 50
            """
        )
        orders_admin = cursor.fetchall()
        cursor.close()
        db.close()
        return render_template('admin_pesanan.html', orders_admin=orders_admin, nama=session['nama'])
    except Error as e:
        return f"Error database: {e}"

#====================================================
#       laporan admin jenis
#====================================================
@app.route('/admin/laporan')
def admin_laporan_page():
    if 'user_id' not in session or session.get('role') != 'admin':
        flash('Akses ditolak')
        return redirect(url_for('login'))

    report_tab_raw = (request.args.get('report') or request.args.get('tab') or '').strip().lower()
    report_tabs = [
        ('penjualan', 'Laporan Penjualan'),
        ('pembayaran', 'Laporan Pembayaran'),
        ('login', 'Aktivitas Login User'),
        ('pengiriman', 'Laporan Pengiriman (Kurir)'),
        ('proses', 'Waktu Proses Pesanan'),
        ('menu_terlaris', 'Menu Terlaris'),
    ]

    # Landing page: tanpa parameter jenis laporan, tampilkan pilihan menu saja (tanpa query data).
    if not report_tab_raw:
        return render_template('admin_laporan_jenis.html')

    allowed_tabs = {k for k, _ in report_tabs}
    report_tab = report_tab_raw
    if report_tab not in allowed_tabs:
        report_tab = 'penjualan'

    report_tab_label = next((label for k, label in report_tabs if k == report_tab), 'Laporan')

    ensure_pesanan_payment_column()
    ensure_order_status_schema()
    ensure_order_tracking_columns()
    ensure_pembayaran_table()
    ensure_pembayaran_columns()
    ensure_delivery_status_column()
    login_activity_enabled = ensure_login_activity_table()
    db = get_db_connection()
    if db is None:
        return "Database tidak bisa diakses"

    try:
        report_filters = resolve_report_filters(request.args)
        report_date_clause, report_date_params = build_date_filter_clause(
            'p.tgl_pesan',
            report_filters.get('start_date'),
            report_filters.get('end_date')
        )

        selected_category_raw = (request.args.get('id_kategori') or '').strip()
        selected_category = selected_category_raw if selected_category_raw.isdigit() else ''
        min_total_terjual_raw = (request.args.get('min_total_terjual') or '').strip()
        min_total_terjual = None
        try:
            if min_total_terjual_raw != '':
                min_total_terjual = int(min_total_terjual_raw)
                if min_total_terjual < 0:
                    min_total_terjual = None
        except ValueError:
            min_total_terjual = None

        report_filters['id_kategori'] = selected_category
        report_filters['min_total_terjual_value'] = (
            str(min_total_terjual) if min_total_terjual is not None else ''
        )

        cursor = db.cursor(dictionary=True)
        cursor.execute(
            """
                SELECT
                    COALESCE(SUM(
                        CASE
                            WHEN DATE(p.tgl_pesan) = CURDATE()
                             AND LOWER(COALESCE(pay.status_bayar, '')) = 'sudah bayar'
                            THEN p.total_harga ELSE 0
                        END
                    ), 0) AS pendapatan_hari,
                    COALESCE(SUM(
                        CASE
                            WHEN YEAR(p.tgl_pesan) = YEAR(CURDATE())
                             AND MONTH(p.tgl_pesan) = MONTH(CURDATE())
                             AND LOWER(COALESCE(pay.status_bayar, '')) = 'sudah bayar'
                            THEN p.total_harga ELSE 0
                        END
                    ), 0) AS pendapatan_bulan,
                    COUNT(*) AS jumlah_pesanan_total,
                    SUM(CASE WHEN DATE(p.tgl_pesan) = CURDATE() THEN 1 ELSE 0 END) AS jumlah_pesanan_hari,
                    SUM(
                        CASE
                            WHEN YEAR(p.tgl_pesan) = YEAR(CURDATE())
                             AND MONTH(p.tgl_pesan) = MONTH(CURDATE())
                            THEN 1 ELSE 0
                        END
                    ) AS jumlah_pesanan_bulan
                FROM tbl_pesanan_haidar p
                LEFT JOIN (
                    SELECT pb.id_pesanan, pb.status_bayar
                    FROM tbl_pembayaran_haidar pb
                    JOIN (
                        SELECT id_pesanan, MAX(id_pembayaran) AS max_id
                        FROM tbl_pembayaran_haidar
                        GROUP BY id_pesanan
                    ) pbl ON pbl.max_id = pb.id_pembayaran
                ) pay ON pay.id_pesanan = p.id_pesanan
            """
        )
        laporan_ringkas = cursor.fetchone() or {}

        daily_summary = {
            'total_pesanan': laporan_ringkas.get('jumlah_pesanan_hari', 0) or 0,
            'total_pendapatan': laporan_ringkas.get('pendapatan_hari', 0) or 0,
        }
        monthly_summary = {
            'total_pesanan': laporan_ringkas.get('jumlah_pesanan_bulan', 0) or 0,
            'total_pendapatan': laporan_ringkas.get('pendapatan_bulan', 0) or 0,
        }

        cursor.execute(
            """
                SELECT
                    COUNT(*) AS total_pesanan,
                    SUM(CASE WHEN LOWER(COALESCE(p.status_pesanan, '')) = %s THEN 1 ELSE 0 END) AS total_selesai,
                    SUM(CASE WHEN LOWER(COALESCE(p.status_pesanan, '')) = %s THEN 1 ELSE 0 END) AS total_dibatalkan,
                    SUM(CASE WHEN LOWER(COALESCE(pay.status_verifikasi, '')) = 'valid' THEN 1 ELSE 0 END) AS pembayaran_valid,
                    COALESCE(SUM(
                        CASE
                            WHEN LOWER(COALESCE(pay.status_verifikasi, '')) = 'valid'
                              OR LOWER(COALESCE(pay.status_bayar, '')) IN ('sudah bayar', 'paid')
                            THEN p.total_harga ELSE 0
                        END
                    ), 0) AS total_omzet,
                    COALESCE(AVG(
                        CASE
                            WHEN LOWER(COALESCE(pay.status_verifikasi, '')) = 'valid'
                              OR LOWER(COALESCE(pay.status_bayar, '')) IN ('sudah bayar', 'paid')
                            THEN p.total_harga ELSE NULL
                        END
                    ), 0) AS rata_rata_transaksi
                FROM tbl_pesanan_haidar p
                LEFT JOIN (
                    SELECT pb.id_pesanan, pb.status_bayar, pb.status_verifikasi
                    FROM tbl_pembayaran_haidar pb
                    JOIN (
                        SELECT id_pesanan, MAX(id_pembayaran) AS max_id
                        FROM tbl_pembayaran_haidar
                        GROUP BY id_pesanan
                    ) pbl ON pbl.max_id = pb.id_pembayaran
                ) pay ON pay.id_pesanan = p.id_pesanan
                WHERE 1=1
            """ + report_date_clause,
            (ORDER_STATUS_DONE, ORDER_STATUS_CANCELED, *report_date_params)
        )
        report_export_summary = cursor.fetchone() or {}

        cursor.execute(
            """
                SELECT
                    COALESCE(SUM(d.jumlah), 0) AS total_item_terjual,
                    COUNT(DISTINCT d.id_menu) AS total_menu_terjual
                FROM tbl_detail_pesanan_haidar d
                JOIN tbl_pesanan_haidar p ON p.id_pesanan = d.id_pesanan
                WHERE LOWER(COALESCE(p.status_pesanan, '')) <> %s
            """ + report_date_clause,
            (ORDER_STATUS_CANCELED, *report_date_params)
        )
        report_item_summary = cursor.fetchone() or {}

        cursor.execute(
            """
                SELECT
                    SUM(CASE WHEN LOWER(COALESCE(pay.status_bayar, '')) IN ('pending', 'belum bayar') THEN 1 ELSE 0 END) AS belum_dibayar,
                    SUM(CASE WHEN LOWER(COALESCE(pay.status_verifikasi, '')) = 'valid' THEN 1 ELSE 0 END) AS valid_count,
                    SUM(CASE WHEN LOWER(COALESCE(pay.status_bayar, '')) IN ('ditolak', 'failed') THEN 1 ELSE 0 END) AS gagal_count
                FROM tbl_pesanan_haidar p
                LEFT JOIN (
                    SELECT pb.id_pesanan, pb.status_bayar, pb.status_verifikasi
                    FROM tbl_pembayaran_haidar pb
                    JOIN (
                        SELECT id_pesanan, MAX(id_pembayaran) AS max_id
                        FROM tbl_pembayaran_haidar
                        GROUP BY id_pesanan
                    ) pbl ON pbl.max_id = pb.id_pembayaran
                ) pay ON pay.id_pesanan = p.id_pesanan
                WHERE 1=1
            """ + report_date_clause,
            tuple(report_date_params)
        )
        payment_overview = cursor.fetchone() or {}

        login_overview = {
            'total_login': 0,
            'total_user_login': 0,
        }
        login_rows = []
        if login_activity_enabled:
            login_date_clause, login_date_params = build_date_filter_clause(
                'la.login_at',
                report_filters.get('start_date'),
                report_filters.get('end_date')
            )
            cursor.execute(
                """
                    SELECT
                        COUNT(*) AS total_login,
                        COUNT(DISTINCT la.id_user) AS total_user_login
                    FROM tbl_login_activity_haidar la
                    WHERE 1=1
                """ + login_date_clause,
                tuple(login_date_params)
            )
            login_overview = cursor.fetchone() or login_overview

            cursor.execute(
                """
                    SELECT
                        la.id_user,
                        COALESCE(NULLIF(la.nama, ''), u.nama, '-') AS nama,
                        COALESCE(NULLIF(la.username, ''), u.username, '-') AS username,
                        COALESCE(NULLIF(la.role, ''), u.role, '-') AS role,
                        COALESCE(la.ip_address, '-') AS ip_address,
                        la.login_at
                    FROM tbl_login_activity_haidar la
                    LEFT JOIN tbl_user_haidar u ON u.id_user = la.id_user
                    WHERE 1=1
                """ + login_date_clause + """
                    ORDER BY la.login_at DESC, la.id_login DESC
                    LIMIT 30
                """,
                tuple(login_date_params)
            )
            login_rows = cursor.fetchall()

        cursor.execute(
            """
                SELECT p.id_pesanan, p.tgl_pesan, u.nama AS nama_pelanggan,
                       COALESCE(pay.metode_pembayaran, pay.metode_bayar, p.metode_pembayaran, '-') AS metode_pembayaran,
                       COALESCE(pay.status_bayar, 'pending') AS status_bayar,
                       COALESCE(pay.status_verifikasi, 'pending') AS status_verifikasi,
                       pay.bukti_pembayaran
                FROM tbl_pesanan_haidar p
                JOIN tbl_user_haidar u ON u.id_user = p.id_user
                LEFT JOIN (
                    SELECT pb.id_pesanan, pb.metode_bayar, pb.metode_pembayaran,
                           pb.status_bayar, pb.status_verifikasi, pb.bukti_pembayaran
                    FROM tbl_pembayaran_haidar pb
                    JOIN (
                        SELECT id_pesanan, MAX(id_pembayaran) AS max_id
                        FROM tbl_pembayaran_haidar
                        GROUP BY id_pesanan
                    ) pbl ON pbl.max_id = pb.id_pembayaran
                ) pay ON pay.id_pesanan = p.id_pesanan
                WHERE 1=1
            """ + report_date_clause + """
                ORDER BY p.tgl_pesan DESC, p.id_pesanan DESC
                LIMIT 30
            """,
            tuple(report_date_params)
        )
        payment_rows = cursor.fetchall()
        for row in payment_rows:
            row['bukti_pembayaran'] = normalize_foto_filename(row.get('bukti_pembayaran'))

        cursor.execute(
            "SELECT id_kategori, nama_kategori FROM tbl_kategori_haidar ORDER BY nama_kategori ASC"
        )
        kategori_options = cursor.fetchall()
        selected_category_label = next(
            (k['nama_kategori'] for k in kategori_options if str(k['id_kategori']) == selected_category),
            None
        )
        if report_tab == 'menu_terlaris':
            filter_parts = []
            if selected_category_label:
                filter_parts.append(f"Kategori: {selected_category_label}")
            if min_total_terjual is not None:
                filter_parts.append(f"Total terjual ≥ {min_total_terjual}")
            report_filters['label'] = ' | '.join(filter_parts) if filter_parts else 'Semua menu terlaris'

        menu_query = (
            """
                SELECT m.nama_menu,
                       COALESCE(k.nama_kategori, '-') AS nama_kategori,
                       SUM(d.jumlah) AS total_terjual,
                       SUM(d.jumlah * d.harga) AS omzet
                FROM tbl_detail_pesanan_haidar d
                JOIN tbl_pesanan_haidar p ON p.id_pesanan = d.id_pesanan
                JOIN tbl_menu_haidar m ON m.id_menu = d.id_menu
                LEFT JOIN tbl_kategori_haidar k ON m.id_kategori = k.id_kategori
                WHERE LOWER(COALESCE(p.status_pesanan, '')) <> %s
            """
        )
        menu_query_params = [ORDER_STATUS_CANCELED]
        if selected_category:
            menu_query += " AND m.id_kategori = %s"
            menu_query_params.append(int(selected_category))
        menu_query += " GROUP BY d.id_menu, m.nama_menu, k.nama_kategori"
        if min_total_terjual is not None:
            menu_query += " HAVING SUM(d.jumlah) >= %s"
            menu_query_params.append(min_total_terjual)
        menu_query += " ORDER BY total_terjual DESC, omzet DESC, m.nama_menu ASC LIMIT 10"

        cursor.execute(menu_query, tuple(menu_query_params))
        menu_terlaris = cursor.fetchall()

        report_sales_rows, report_sales_subtotal = fetch_sales_report_rows(
            cursor,
            report_date_clause,
            report_date_params,
            excluded_statuses=[ORDER_STATUS_CANCELED]
        )

        cursor.execute(
            """
                SELECT p.id_pesanan, cust.nama AS nama_pelanggan, kurir.nama AS nama_kurir,
                       COALESCE(p.status_pengiriman, '-') AS status_pengiriman,
                       pay.alamat_pengirim, p.tgl_siap_dikirim, p.tgl_dikirim, p.tgl_selesai,
                       CASE
                           WHEN p.tgl_dikirim IS NOT NULL AND p.tgl_selesai IS NOT NULL
                           THEN TIMESTAMPDIFF(MINUTE, p.tgl_dikirim, p.tgl_selesai)
                           ELSE NULL
                       END AS durasi_pengiriman_menit
                FROM tbl_pesanan_haidar p
                JOIN tbl_user_haidar cust ON p.id_user = cust.id_user
                LEFT JOIN tbl_user_haidar kurir ON p.kurir_id = kurir.id_user
                LEFT JOIN (
                    SELECT pb.id_pesanan, pb.alamat_pengirim
                    FROM tbl_pembayaran_haidar pb
                    JOIN (
                        SELECT id_pesanan, MAX(id_pembayaran) AS max_id
                        FROM tbl_pembayaran_haidar
                        GROUP BY id_pesanan
                    ) pbl ON pbl.max_id = pb.id_pembayaran
                ) pay ON pay.id_pesanan = p.id_pesanan
                WHERE (
                    p.status_pesanan IN (%s, %s, %s)
                    OR p.kurir_id IS NOT NULL
                )
            """ + report_date_clause + """
                ORDER BY COALESCE(p.tgl_dikirim, p.tgl_siap_dikirim, p.tgl_pesan) DESC, p.id_pesanan DESC
                LIMIT 30
            """,
            (
                ORDER_STATUS_READY_TO_SHIP,
                ORDER_STATUS_DELIVERING,
                ORDER_STATUS_DONE,
                *report_date_params,
            )
        )
        shipping_rows = cursor.fetchall()
        for row in shipping_rows:
            row['nama_kurir'] = row.get('nama_kurir') or 'Belum diambil kurir'
            row['alamat_pengirim'] = row.get('alamat_pengirim') or '-'

        cursor.execute(
            """
                SELECT
                    COUNT(*) AS total_selesai,
                    SUM(CASE WHEN p.tgl_selesai > p.tgl_pesan THEN 1 ELSE 0 END) AS total_durasi_valid,
                    AVG(
                        CASE
                            WHEN p.tgl_selesai > p.tgl_pesan
                            THEN TIMESTAMPDIFF(SECOND, p.tgl_pesan, p.tgl_selesai)
                            ELSE NULL
                        END
                    ) AS rata_rata_detik,
                    MIN(
                        CASE
                            WHEN p.tgl_selesai > p.tgl_pesan
                            THEN TIMESTAMPDIFF(SECOND, p.tgl_pesan, p.tgl_selesai)
                            ELSE NULL
                        END
                    ) AS tercepat_detik,
                    MAX(
                        CASE
                            WHEN p.tgl_selesai > p.tgl_pesan
                            THEN TIMESTAMPDIFF(SECOND, p.tgl_pesan, p.tgl_selesai)
                            ELSE NULL
                        END
                    ) AS terlama_detik
                FROM tbl_pesanan_haidar p
                WHERE p.status_pesanan = %s
                  AND p.tgl_selesai IS NOT NULL
            """ + report_date_clause,
            (ORDER_STATUS_DONE, *report_date_params)
        )
        process_summary = cursor.fetchone() or {}

        cursor.execute(
            """
                SELECT p.id_pesanan, u.nama AS nama_pelanggan,
                       p.tgl_pesan, p.tgl_selesai,
                       TIMESTAMPDIFF(SECOND, p.tgl_pesan, p.tgl_selesai) AS durasi_detik
                FROM tbl_pesanan_haidar p
                JOIN tbl_user_haidar u ON u.id_user = p.id_user
                WHERE p.status_pesanan = %s
                  AND p.tgl_selesai IS NOT NULL
            """ + report_date_clause + """
                ORDER BY p.tgl_selesai DESC, p.id_pesanan DESC
                LIMIT 20
            """,
            (ORDER_STATUS_DONE, *report_date_params)
        )
        process_rows = cursor.fetchall()

        total_completed = int(process_summary.get('total_selesai') or 0)
        valid_process_count = int(process_summary.get('total_durasi_valid') or 0)
        avg_seconds = process_summary.get('rata_rata_detik')

        process_summary['rata_rata_label'] = format_duration_label(avg_seconds, 'Belum bisa dihitung')
        process_summary['tercepat_label'] = format_duration_label(
            process_summary.get('tercepat_detik'),
            'Belum bisa dihitung'
        )
        process_summary['terlama_label'] = format_duration_label(
            process_summary.get('terlama_detik'),
            'Belum bisa dihitung'
        )

        for row in process_rows:
            row['durasi_label'] = format_duration_label(row.get('durasi_detik'), 'Belum tercatat')

        if total_completed <= 0:
            process_insight = 'Belum ada pesanan selesai untuk dianalisis.'
        elif valid_process_count <= 0:
            process_insight = (
                'Sudah ada pesanan selesai, tetapi waktu prosesnya belum tercatat lengkap '
                'sehingga rata-rata belum bisa dihitung.'
            )
        elif avg_seconds >= 7200:
            process_insight = 'Rata-rata proses cukup lama. Kemungkinan ada bottleneck di kasir atau dapur.'
        elif avg_seconds >= 3600:
            process_insight = 'Waktu proses masih perlu dipantau. Ada potensi antrean di tahap kasir atau dapur.'
        else:
            process_insight = 'Waktu proses masih tergolong aman dan relatif cepat.'

        report_period_display = build_report_period_display(report_filters)
        report_date_range = build_report_date_range(report_filters, report_sales_rows)
        report_top_menu = menu_terlaris[0] if menu_terlaris else None
        report_signature = {
            'created_by': session.get('nama') or 'Petugas',
            'role_label': ROLE_LABELS.get(session.get('role'), 'Petugas'),
            'generated_on': format_date_indonesian(date.today()),
        }
        report_identity = {
            'title': report_tab_label,
            'store_name': 'Idarlicious Food',
            'store_caption': 'Ringkasan hasil penjualan dan performa menu toko.',
            'period_label': (
                report_filters.get('label') if report_tab == 'menu_terlaris' else report_period_display
            ),
            'logo_path': 'branding/idarlicious-report-logo.jpeg',
            'from_label': report_date_range.get('from_label'),
            'to_label': report_date_range.get('to_label'),
        }

        cursor.close()
        db.close()

        # Render per jenis laporan supaya data tidak nyatu di satu halaman.
        if report_tab == 'penjualan':
            template_name = 'admin_laporan_penjualan.html'
        elif report_tab == 'pembayaran':
            template_name = 'admin_laporan_pembayaran.html'
        elif report_tab == 'login':
            template_name = 'admin_laporan_login.html'
        elif report_tab == 'pengiriman':
            template_name = 'admin_laporan_pengiriman.html'
        elif report_tab == 'proses':
            template_name = 'admin_laporan_proses.html'
        elif report_tab == 'menu_terlaris':
            template_name = 'admin_laporan_menu_terlaris.html'

        return render_template(
            template_name,
            daily_summary=daily_summary,
            monthly_summary=monthly_summary,
            payment_overview=payment_overview,
            payment_rows=payment_rows,
            shipping_rows=shipping_rows,
            process_summary=process_summary,
            process_rows=process_rows,
            process_insight=process_insight,
            menu_terlaris=menu_terlaris,
            laporan_total=laporan_ringkas,
            report_tabs=report_tabs,
            report_tab=report_tab,
            report_tab_label=report_tab_label,
            report_filters=report_filters,
            report_export_summary=report_export_summary,
            report_item_summary=report_item_summary,
            report_top_menu=report_top_menu,
            report_signature=report_signature,
            report_identity=report_identity,
            report_sales_rows=report_sales_rows,
            report_sales_subtotal=report_sales_subtotal,
            kategori_options=locals().get('kategori_options', []),
            login_overview=login_overview,
            login_rows=login_rows
        )
    except Error as e:
        return f"Error database: {e}"

#====================================================
#       ADMIN: CATEGORY MANAGEMENT
#====================================================
@app.route('/admin/kategori/add', methods=['POST'])
def admin_add_kategori():
    if 'user_id' not in session or session.get('role') != 'admin':
        flash('Akses ditolak')
        return redirect(url_for('login'))

    nama = request.form.get('nama_kategori')
    if not nama:
        flash('Nama kategori harus diisi')
        return redirect(url_for('admin_kategori_page'))

    db = get_db_connection()
    try:
        cursor = db.cursor()
        # Sinkronkan AUTO_INCREMENT agar mengikuti ID terakhir yang masih ada.
        cursor.execute('SELECT COALESCE(MAX(id_kategori), 0) + 1 FROM tbl_kategori_haidar')
        next_id = cursor.fetchone()[0]
        cursor.execute(f'ALTER TABLE tbl_kategori_haidar AUTO_INCREMENT = {int(next_id)}')
        cursor.execute('INSERT INTO tbl_kategori_haidar (nama_kategori) VALUES (%s)', (nama,))
        db.commit()
        cursor.close()
        db.close()
        flash('Kategori berhasil ditambahkan')
        return redirect(url_for('admin_kategori_page'))
    except Error as e:
        try:
            db.rollback()
        except Exception:
            pass
        cursor.close()
        db.close()
        flash(f'Gagal menambah kategori: {e}')
        return redirect(url_for('admin_kategori_page'))


@app.route('/admin/kategori/edit/<int:id_kategori>', methods=['POST'])
def admin_edit_kategori(id_kategori):
    if 'user_id' not in session or session.get('role') != 'admin':
        flash('Akses ditolak')
        return redirect(url_for('login'))

    nama = request.form.get('nama_kategori')
    if not nama:
        flash('Nama kategori harus diisi')
        return redirect(url_for('admin_kategori_page'))

    db = get_db_connection()
    try:
        cursor = db.cursor()
        cursor.execute('UPDATE tbl_kategori_haidar SET nama_kategori=%s WHERE id_kategori=%s', (nama, id_kategori))
        db.commit()
        cursor.close()
        db.close()
        flash('Kategori berhasil diperbarui')
        return redirect(url_for('admin_kategori_page'))
    except Error as e:
        try:
            db.rollback()
        except Exception:
            pass
        cursor.close()
        db.close()
        flash(f'Gagal mengubah kategori: {e}')
        return redirect(url_for('admin_kategori_page'))


@app.route('/admin/kategori/delete/<int:id_kategori>', methods=['POST'])
def admin_delete_kategori(id_kategori):
    if 'user_id' not in session or session.get('role') != 'admin':
        flash('Akses ditolak')
        return redirect(url_for('login'))

    ensure_menu_kategori_fk_cascade()

    db = get_db_connection()
    if db is None:
        flash('Database tidak bisa diakses')
        return redirect(url_for('admin_kategori_page'))

    cursor = None
    try:
        cursor = db.cursor()
        cursor.execute('SELECT COUNT(*) FROM tbl_menu_haidar WHERE id_kategori=%s', (id_kategori,))
        row = cursor.fetchone()
        jumlah_menu_terhapus = row[0] if row else 0

        cursor.execute('DELETE FROM tbl_kategori_haidar WHERE id_kategori=%s', (id_kategori,))
        db.commit()

        if cursor.rowcount == 0:
            flash('Kategori tidak ditemukan')
        elif jumlah_menu_terhapus > 0:
            flash(f'Kategori berhasil dihapus. {jumlah_menu_terhapus} menu ikut dihapus')
        else:
            flash('Kategori berhasil dihapus')
        return redirect(url_for('admin_kategori_page'))
    except Error as e:
        try:
            db.rollback()
        except Exception:
            pass
        flash(f'Gagal menghapus kategori: {e}')
        return redirect(url_for('admin_kategori_page'))
    finally:
        if cursor:
            cursor.close()
        db.close()

#====================================================
#       ADMIN: UPDATE ORDER STATUS
#====================================================
@app.route('/admin/pesanan/update_status', methods=['POST'])
def admin_update_status_pesanan():
    if 'user_id' not in session or session.get('role') != 'admin':
        flash('Akses ditolak')
        return redirect(url_for('login'))

    id_pesanan = request.form.get('id_pesanan')
    new_status = (request.form.get('status_pesanan') or '').strip().lower()
    allowed_status = set(ORDER_STATUS_CHOICES)
    if not id_pesanan or new_status not in allowed_status:
        flash('Data status pesanan tidak valid')
        return redirect(url_for('admin_pesanan_page'))

    ensure_order_status_schema()
    ensure_order_tracking_columns()
    ensure_delivery_status_column()

    db = get_db_connection()
    if db is None:
        flash('Database tidak bisa diakses')
        return redirect(url_for('admin_pesanan_page'))

    try:
        cursor = db.cursor(dictionary=True)
        assigned_kurir_id = None
        status_message = None

        if new_status == ORDER_STATUS_DELIVERING:
            cursor.execute(
                "SELECT tipe_pesanan, kurir_id FROM tbl_pesanan_haidar WHERE id_pesanan = %s",
                (id_pesanan,)
            )
            order_row = cursor.fetchone()
            order_type = (order_row['tipe_pesanan'] or '').strip().lower() if order_row else 'delivery'

            if order_type == 'pickup':
                cursor.close()
                db.close()
                flash('Pesanan pickup tidak bisa langsung ditandai sebagai dikirim oleh kurir')
                return redirect(url_for('admin_pesanan_page'))

            if order_row and order_row.get('kurir_id'):
                assigned_kurir_id = order_row['kurir_id']
            else:
                kurir = assign_order_to_available_kurir(id_pesanan)
                if kurir:
                    assigned_kurir_id = kurir['id_user']
                    status_message = f'Pesanan #{id_pesanan} otomatis diberikan ke kurir {kurir["nama"]}'
                else:
                    new_status = ORDER_STATUS_READY_TO_SHIP
                    status_message = f'Tidak ada kurir tersedia. Pesanan #{id_pesanan} tetap siap dikirim'

        if new_status == ORDER_STATUS_READY_TO_SHIP and status_message is None:
            cursor.execute("SELECT tipe_pesanan FROM tbl_pesanan_haidar WHERE id_pesanan = %s", (id_pesanan,))
            order_row = cursor.fetchone()
            order_type = (order_row['tipe_pesanan'] or '').strip().lower() if order_row else 'delivery'

        assignments, params = build_order_status_update(new_status, kurir_id=assigned_kurir_id)
        params.append(id_pesanan)
        cursor.execute(
            f"""
            UPDATE tbl_pesanan_haidar
            SET {', '.join(assignments)}
            WHERE id_pesanan=%s
            """,
            tuple(params)
        )

        db.commit()
        cursor.close()
        db.close()

        if status_message:
            flash(status_message)
        elif new_status == ORDER_STATUS_READY_TO_SHIP:
            if order_type == 'pickup':
                flash(f'Pesanan #{id_pesanan} pickup siap diambil dan tidak dikirim oleh kurir')
            else:
                kurir = assign_order_to_available_kurir(id_pesanan)
                if kurir:
                    flash(f'Pesanan #{id_pesanan} otomatis diberikan ke kurir {kurir["nama"]}')
                else:
                    flash(f'Pesanan #{id_pesanan} siap dikirim dan menunggu kurir tersedia')
        else:
            flash('Status pesanan berhasil diperbarui')

        return redirect(url_for('admin_pesanan_page'))
    except Error as e:
        try:
            db.rollback()
        except Exception:
            pass
        cursor.close()
        db.close()
        flash(f'Gagal memperbarui status pesanan: {e}')
        return redirect(url_for('admin_pesanan_page'))


# =====================================================
# MENU BY CATEGORY
# =====================================================

@app.route('/menu/<int:id_kategori>')
def menu_by_kategori(id_kategori):
    if 'user_id' not in session or session.get('role') == 'admin':
        return redirect(url_for('login'))

    ensure_menu_columns()
    db = get_db_connection()
    if db is None:
        return "Database tidak bisa diakses"

    try:
        cursor = db.cursor(dictionary=True)
        query = """
            SELECT *
            FROM tbl_menu_haidar
            WHERE id_kategori=%s
              AND status='tersedia'
              AND (stok IS NULL OR stok > 0)
        """
        cursor.execute(query, (id_kategori,))
        menus = cursor.fetchall()
        for row in menus:
            row['foto'] = normalize_foto_filename(row.get('foto'))

        cursor.close()
        db.close()

        return render_template('menu.html', menu=menus, nama=session['nama'])

    except Error as e:
        return f"Error database: {e}"


# =====================================================
# ADMIN: MENU MANAGEMENT
# =====================================================

@app.route('/admin/menu/add', methods=['POST'])
def admin_add_menu():
    if 'user_id' not in session or session.get('role') != 'admin':
        flash('Akses ditolak')
        return redirect(url_for('login'))

    ensure_menu_columns()

    nama_menu = (request.form.get('nama_menu') or '').strip()
    harga_raw = (request.form.get('harga') or '').strip()
    stok_raw = (request.form.get('stok') or '').strip()
    id_kategori_raw = (request.form.get('id_kategori') or '').strip()
    status = (request.form.get('status') or 'tersedia').strip().lower()
    deskripsi = (request.form.get('deskripsi') or '').strip()
    foto_file = request.files.get('foto')

    if not nama_menu or not harga_raw or not stok_raw or not id_kategori_raw:
        flash('Nama menu, harga, stok, dan kategori wajib diisi')
        return redirect(url_for('menu'))

    allowed_status = {'tersedia', 'habis'}
    if status not in allowed_status:
        status = 'tersedia'

    try:
        harga = int(harga_raw)
        stok = int(stok_raw)
        id_kategori = int(id_kategori_raw)
        if harga < 0 or stok < 0:
            raise ValueError
    except ValueError:
        flash('Harga, stok, atau kategori tidak valid')
        return redirect(url_for('menu'))

    if stok == 0:
        status = 'habis'

    db = get_db_connection()
    if db is None:
        flash('Database tidak bisa diakses')
        return redirect(url_for('menu'))

    try:
        cursor = db.cursor(dictionary=True)
        cursor.execute('SELECT id_kategori FROM tbl_kategori_haidar WHERE id_kategori=%s', (id_kategori,))
        if not cursor.fetchone():
            cursor.close()
            db.close()
            flash('Kategori tidak ditemukan')
            return redirect(url_for('menu'))

        foto_name = None
        if foto_file and foto_file.filename:
            if not is_allowed_image(foto_file.filename):
                cursor.close()
                db.close()
                flash('Format foto harus jpg, jpeg, png, atau webp')
                return redirect(url_for('menu'))
            original_name = secure_filename(foto_file.filename)
            ext = original_name.rsplit('.', 1)[1].lower()
            foto_name = f"menu_new_{int(time.time())}.{ext}"
            upload_dir = os.path.join(app.root_path, 'static', 'uploads')
            os.makedirs(upload_dir, exist_ok=True)
            foto_file.save(os.path.join(upload_dir, foto_name))

        insert_q = """
            INSERT INTO tbl_menu_haidar (nama_menu, harga, stok, id_kategori, status, deskripsi, foto)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """
        cursor.execute(insert_q, (nama_menu, harga, stok, id_kategori, status, deskripsi, foto_name))
        db.commit()
        cursor.close()
        db.close()
        flash('Menu berhasil ditambahkan')
        return redirect(url_for('menu'))
    except Error as e:
        try:
            db.rollback()
        except Exception:
            pass
        try:
            cursor.close()
            db.close()
        except Exception:
            pass
        flash(f'Gagal menambah menu: {e}')
        return redirect(url_for('menu'))


@app.route('/admin/menu/delete/<int:id_menu>', methods=['POST'])
def admin_delete_menu(id_menu):
    if 'user_id' not in session or session.get('role') != 'admin':
        flash('Akses ditolak')
        return redirect(url_for('login'))

    db = get_db_connection()
    if db is None:
        flash('Database tidak bisa diakses')
        return redirect(url_for('menu'))

    try:
        cursor = db.cursor()
        cursor.execute('DELETE FROM tbl_menu_haidar WHERE id_menu=%s', (id_menu,))
        db.commit()
        cursor.close()
        db.close()
        flash('Menu berhasil dihapus')
        return redirect(url_for('menu'))
    except Error as e:
        try:
            db.rollback()
        except Exception:
            pass
        try:
            cursor.close()
            db.close()
        except Exception:
            pass
        flash(f'Gagal hapus menu: {e}')
        return redirect(url_for('menu'))


# =====================================================
# ADMIN: EDIT MENU
# =====================================================

@app.route('/admin/edit_menu/<int:id_menu>', methods=['GET', 'POST'])
def admin_edit_menu(id_menu):
    if 'user_id' not in session or session.get('role') != 'admin':
        flash('Akses ditolak')
        return redirect(url_for('login'))

    ensure_menu_columns()
    db = get_db_connection()
    if db is None:
        return "Database tidak bisa diakses"

    try:
        cursor = db.cursor(dictionary=True)
        if request.method == 'POST':
            nama_menu = (request.form.get('nama_menu') or '').strip()
            harga_raw = (request.form.get('harga') or '').strip()
            stok_raw = (request.form.get('stok') or '').strip()
            id_kategori_raw = (request.form.get('id_kategori') or '').strip()
            status = (request.form.get('status') or 'tersedia').strip().lower()
            deskripsi = request.form.get('deskripsi')
            foto_file = request.files.get('foto')

            allowed_status = {'tersedia', 'habis'}
            if status not in allowed_status:
                status = 'tersedia'

            try:
                harga = int(harga_raw)
                stok = int(stok_raw)
                id_kategori = int(id_kategori_raw)
                if harga < 0 or stok < 0:
                    raise ValueError
            except ValueError:
                flash('Harga, stok, atau kategori tidak valid')
                return redirect(url_for('admin_edit_menu', id_menu=id_menu))

            if stok == 0:
                status = 'habis'

            cursor.execute('SELECT foto FROM tbl_menu_haidar WHERE id_menu=%s', (id_menu,))
            current_menu = cursor.fetchone()
            current_foto = current_menu.get('foto') if current_menu else None
            new_foto = current_foto

            if foto_file and foto_file.filename:
                if not is_allowed_image(foto_file.filename):
                    cursor.close()
                    db.close()
                    flash('Format foto harus jpg, jpeg, png, atau webp')
                    return redirect(url_for('admin_edit_menu', id_menu=id_menu))

                original_name = secure_filename(foto_file.filename)
                ext = original_name.rsplit('.', 1)[1].lower()
                unique_name = f"menu_{id_menu}_{int(time.time())}.{ext}"
                upload_dir = os.path.join(app.root_path, 'static', 'uploads')
                os.makedirs(upload_dir, exist_ok=True)
                save_path = os.path.join(upload_dir, unique_name)
                foto_file.save(save_path)
                new_foto = unique_name

            update_q = """
                UPDATE tbl_menu_haidar
                SET nama_menu=%s, harga=%s, stok=%s, id_kategori=%s, status=%s, deskripsi=%s, foto=%s
                WHERE id_menu=%s
            """
            cursor.execute(update_q, (nama_menu, harga, stok, id_kategori, status, deskripsi, new_foto, id_menu))
            db.commit()

            cursor.close()
            db.close()
            flash('Menu berhasil diperbarui')
            return redirect(url_for('menu'))

        cursor.execute('SELECT * FROM tbl_menu_haidar WHERE id_menu=%s', (id_menu,))
        menu = cursor.fetchone()
        if menu:
            menu['foto'] = normalize_foto_filename(menu.get('foto'))
        cursor.execute('SELECT * FROM tbl_kategori_haidar')
        kategori = cursor.fetchall()

        cursor.close()
        db.close()

        if not menu:
            flash('Menu tidak ditemukan')
            return redirect(url_for('menu'))

        return render_template('edit_menu.html', menu=menu, kategori=kategori)

    except Error as e:
        return f"Error database: {e}"


# =====================================================
# ORDER HISTORY & REVIEWS
# =====================================================

@app.route('/riwayat')
def riwayat():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    # Only pembeli can access riwayat page
    if session.get('role') == 'kurir':
        flash('Akses ditolak')
        return redirect(url_for('dashboard_kurir'))
    if session.get('role') == 'kasir':
        flash('Akses ditolak')
        return redirect(url_for('dashboard_kasir'))
    ensure_pesanan_payment_column()
    ensure_order_status_schema()
    ensure_pembayaran_table()
    ensure_pembayaran_columns()
    if not ensure_order_ongkir_column():
        return "Database tidak bisa diakses"
    db = get_db_connection()
    if db is None:
        return "Database tidak bisa diakses"

    try:
        ensure_ulasan_table()
        active_status = (request.args.get('status') or 'all').lower()
        allowed_status = {'all', *ORDER_STATUS_CHOICES}
        if active_status not in allowed_status:
            active_status = 'all'

        cursor = db.cursor(dictionary=True)
        query = """
            SELECT p.id_pesanan, p.tgl_pesan, p.total_harga, p.ongkir, p.status_pesanan, p.tipe_pesanan,
                   p.metode_pembayaran, pay.metode_bayar, pay.status_bayar,
                   pay.status_verifikasi, pay.alamat_pengirim,
                   d.id_menu, m.nama_menu, d.jumlah, d.harga
            FROM tbl_pesanan_haidar p
            JOIN tbl_detail_pesanan_haidar d ON p.id_pesanan = d.id_pesanan
            JOIN tbl_menu_haidar m ON d.id_menu = m.id_menu
            LEFT JOIN (
                SELECT pb.id_pesanan, pb.metode_bayar, pb.status_bayar,
                       pb.status_verifikasi, pb.alamat_pengirim
                FROM tbl_pembayaran_haidar pb
                JOIN (
                    SELECT id_pesanan, MAX(id_pembayaran) AS max_id
                    FROM tbl_pembayaran_haidar
                    GROUP BY id_pesanan
                ) pbl ON pbl.max_id = pb.id_pembayaran
            ) pay ON pay.id_pesanan = p.id_pesanan
            WHERE p.id_user = %s
        """
        params = [session['user_id']]
        if active_status != 'all':
            query += " AND p.status_pesanan = %s"
            params.append(active_status)
        query += " ORDER BY p.tgl_pesan DESC, p.id_pesanan DESC"
        cursor.execute(query, tuple(params))
        rows = cursor.fetchall()
        cursor.close()

        grouped = {}
        for row in rows:
            pid = row['id_pesanan']
            if pid not in grouped:
                grouped[pid] = {
                    'id_pesanan': pid,
                    'tgl_pesan': row['tgl_pesan'],
                    'total_harga': row['total_harga'],
                    'ongkir': row['ongkir'],
                    'status_pesanan': row['status_pesanan'],
                    'tipe_pesanan': row.get('tipe_pesanan') or 'delivery',
                    'metode_pembayaran': row.get('metode_pembayaran') or row.get('metode_bayar') or '-',
                    'status_bayar': row.get('status_bayar') or '-',
                    'status_verifikasi': row.get('status_verifikasi') or '-',
                    'alamat_pengirim': row.get('alamat_pengirim') or '-',
                    'invoice_no': make_invoice_no(row['id_pesanan'], row['tgl_pesan']),
                    'detail_items': []
                }
            grouped[pid]['detail_items'].append(
                {
                    'id_menu': row['id_menu'] if 'id_menu' in row else None,
                    'nama_menu': row['nama_menu'],
                    'jumlah': row['jumlah'],
                    'harga': row['harga']
                }
            )

        # Attach one review per order.
        order_ids = list(grouped.keys())
        review_map = {}
        if order_ids:
            cursor = db.cursor(dictionary=True)
            placeholders = ','.join(['%s'] * len(order_ids))
            review_q = f"""
                SELECT id_pesanan, rating, ulasan, tgl_ulasan, id_ulasan
                FROM tbl_ulasan_haidar
                WHERE id_user=%s AND id_pesanan IN ({placeholders})
                ORDER BY tgl_ulasan DESC, id_ulasan DESC
            """
            cursor.execute(review_q, (session['user_id'], *order_ids))
            review_rows = cursor.fetchall()
            cursor.close()
            for rv in review_rows:
                pid = rv['id_pesanan']
                if pid not in review_map:
                    review_map[pid] = rv

        for p in grouped.values():
            existing = review_map.get(p['id_pesanan'])
            p['rating'] = existing.get('rating') if existing else None
            p['ulasan'] = (existing.get('ulasan') or '') if existing else ''

        db.close()

        pesanan_grouped = list(grouped.values())
        pending_orders = [p for p in pesanan_grouped if p.get('status_pesanan') == ORDER_STATUS_WAITING_CONFIRMATION]
        pending_count = len(pending_orders)
        pending_total = sum(p.get('total_harga', 0) for p in pending_orders)
        return render_template(
            'riwayat.html',
            pesanan=pesanan_grouped,
            pending_count=pending_count,
            pending_total=pending_total,
            active_status=active_status,
            nama=session['nama']
        )

    except Error as e:
        return f"Error database: {e}"

# =====================================================
# ORDER AGAIN & ADD REVIEW
# =====================================================
@app.route('/pesan_lagi/<int:id_pesanan>', methods=['POST'])
def pesan_lagi(id_pesanan):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    ensure_pesanan_payment_column()
    ensure_pembayaran_table()
    db = get_db_connection()
    if db is None:
        flash('Database tidak bisa diakses')
        return redirect(url_for('riwayat'))

    try:
        cursor = db.cursor(dictionary=True)
        db.start_transaction()

        cursor.execute(
            """
                SELECT id_pesanan, status_pesanan, metode_pembayaran
                FROM tbl_pesanan_haidar
                WHERE id_pesanan=%s AND id_user=%s
                FOR UPDATE
            """,
            (id_pesanan, session['user_id'])
        )
        order = cursor.fetchone()
        if not order:
            db.rollback()
            cursor.close()
            db.close()
            flash('Pesanan tidak ditemukan')
            return redirect(url_for('riwayat'))

        if order.get('status_pesanan') != 'selesai':
            db.rollback()
            cursor.close()
            db.close()
            flash('Pesan lagi hanya bisa dari pesanan yang sudah selesai')
            return redirect(url_for('riwayat'))

        metode_pembayaran_order, metode_bayar_tabel = normalize_payment_methods(order.get('metode_pembayaran'))

        cursor.execute(
            """
                SELECT d.id_menu, d.jumlah
                FROM tbl_detail_pesanan_haidar d
                WHERE d.id_pesanan=%s
            """,
            (id_pesanan,)
        )
        detail_rows = cursor.fetchall()
        if not detail_rows:
            db.rollback()
            cursor.close()
            db.close()
            flash('Detail pesanan tidak ditemukan')
            return redirect(url_for('riwayat'))

        total = 0
        menu_rows = []
        for row in detail_rows:
            id_menu = row['id_menu']
            jumlah = int(row['jumlah'])
            cursor.execute(
                "SELECT id_menu, nama_menu, harga, stok, status FROM tbl_menu_haidar WHERE id_menu=%s FOR UPDATE",
                (id_menu,)
            )
            m = cursor.fetchone()
            if not m or m.get('status') != 'tersedia':
                db.rollback()
                cursor.close()
                db.close()
                flash('Ada menu yang sudah tidak tersedia untuk dipesan ulang')
                return redirect(url_for('riwayat'))

            stok = m.get('stok')
            if stok is not None and stok < jumlah:
                db.rollback()
                cursor.close()
                db.close()
                flash(f"Stok tidak cukup untuk menu '{m.get('nama_menu')}' saat pesan lagi")
                return redirect(url_for('riwayat'))

            harga = m.get('harga')
            total += harga * jumlah
            menu_rows.append((id_menu, jumlah, harga))

        cursor.execute("SELECT COALESCE(MAX(id_pesanan), 0) + 1 AS next_id FROM tbl_pesanan_haidar")
        next_id = cursor.fetchone()['next_id']
        cursor.execute(f"ALTER TABLE tbl_pesanan_haidar AUTO_INCREMENT = {int(next_id)}")
        cursor.execute(
            """
                INSERT INTO tbl_pesanan_haidar (id_user, tgl_pesan, total_harga, metode_pembayaran, status_pesanan)
                VALUES (%s, NOW(), %s, %s, 'diproses')
            """,
            (session['user_id'], total, metode_pembayaran_order)
        )
        cursor.execute("SELECT LAST_INSERT_ID() as id")
        new_id = cursor.fetchone()['id']

        for id_menu, jumlah, harga in menu_rows:
            cursor.execute(
                "INSERT INTO tbl_detail_pesanan_haidar (id_pesanan, id_menu, jumlah, harga) VALUES (%s, %s, %s, %s)",
                (new_id, id_menu, jumlah, harga)
            )
            update_menu_stock_after_sale(cursor, id_menu, jumlah)

        upsert_order_payment(cursor, new_id, metode_bayar_tabel, 'sudah bayar')

        db.commit()
        cursor.close()
        db.close()
        flash(f'Pesan lagi berhasil dibuat sebagai pesanan #{new_id} ({metode_pembayaran_order.upper()})')
        return redirect(url_for('riwayat'))
    except Error as e:
        try:
            db.rollback()
        except Exception:
            pass
        cursor.close()
        db.close()
        flash(f'Error saat pesan lagi: {e}')
        return redirect(url_for('riwayat'))

#====================================================
#       ADD ULASAN
#====================================================
@app.route('/ulasan/add', methods=['POST'])
def tambah_ulasan():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    ensure_ulasan_table()

    id_pesanan = request.form.get('id_pesanan')
    rating_raw = request.form.get('rating')
    ulasan = (request.form.get('ulasan') or '').strip()

    try:
        id_pesanan = int(id_pesanan)
        rating = int(rating_raw)
    except (TypeError, ValueError):
        flash('Data ulasan tidak valid')
        return redirect(url_for('riwayat', status='selesai'))

    if rating < 1 or rating > 5:
        flash('Rating harus antara 1 sampai 5')
        return redirect(url_for('riwayat', status='selesai'))

    db = get_db_connection()
    if db is None:
        flash('Database tidak bisa diakses')
        return redirect(url_for('riwayat', status='selesai'))

    try:
        cursor = db.cursor(dictionary=True)
        cursor.execute(
            """
                SELECT p.id_pesanan
                FROM tbl_pesanan_haidar p
                WHERE p.id_pesanan=%s
                  AND p.id_user=%s
                  AND p.status_pesanan='selesai'
                LIMIT 1
            """,
            (id_pesanan, session['user_id'])
        )
        valid = cursor.fetchone()
        if not valid:
            cursor.close()
            db.close()
            flash('Pesanan tidak valid untuk diberi ulasan')
            return redirect(url_for('riwayat', status='selesai'))

        cursor.execute(
            "SELECT MIN(id_menu) AS id_menu FROM tbl_detail_pesanan_haidar WHERE id_pesanan=%s",
            (id_pesanan,)
        )
        detail = cursor.fetchone()
        id_menu = detail.get('id_menu') if detail else None
        if not id_menu:
            cursor.close()
            db.close()
            flash('Detail pesanan tidak ditemukan')
            return redirect(url_for('riwayat', status='selesai'))

        cursor.execute(
            "DELETE FROM tbl_ulasan_haidar WHERE id_user=%s AND id_pesanan=%s",
            (session['user_id'], id_pesanan)
        )
        cursor.execute(
            """
                INSERT INTO tbl_ulasan_haidar (id_pesanan, id_menu, id_user, rating, ulasan)
                VALUES (%s, %s, %s, %s, %s)
            """,
            (id_pesanan, id_menu, session['user_id'], rating, ulasan)
        )
        db.commit()
        cursor.close()
        db.close()
        flash('Ulasan berhasil disimpan')
        return redirect(url_for('riwayat', status='selesai'))
    except Error as e:
        try:
            db.rollback()
        except Exception:
            pass
        cursor.close()
        db.close()
        flash(f'Error saat simpan ulasan: {e}')
        return redirect(url_for('riwayat', status='selesai'))


def fetch_invoice_data(id_pesanan):
    """Ambil data invoice untuk ditampilkan atau diunduh."""
    ensure_pesanan_payment_column()
    ensure_pembayaran_table()
    if not ensure_order_ongkir_column():
        return None, 'Database tidak bisa diakses'
    db = get_db_connection()
    if db is None:
        return None, 'Database tidak bisa diakses'
    try:
        cursor = db.cursor(dictionary=True)
        cursor.execute(
            """
                SELECT p.id_pesanan, p.id_user, p.tgl_pesan, p.total_harga, p.ongkir, p.status_pesanan,
                       p.metode_pembayaran, pay.metode_bayar, pay.status_bayar, u.nama
                FROM tbl_pesanan_haidar p
                JOIN tbl_user_haidar u ON p.id_user = u.id_user
                LEFT JOIN (
                    SELECT pb.id_pesanan, pb.metode_bayar, pb.status_bayar
                    FROM tbl_pembayaran_haidar pb
                    JOIN (
                        SELECT id_pesanan, MAX(id_pembayaran) AS max_id
                        FROM tbl_pembayaran_haidar
                        GROUP BY id_pesanan
                    ) pbl ON pbl.max_id = pb.id_pembayaran
                ) pay ON pay.id_pesanan = p.id_pesanan
                WHERE p.id_pesanan=%s
                LIMIT 1
            """,
            (id_pesanan,)
        )
        header = cursor.fetchone()
        if not header:
            cursor.close()
            db.close()
            return None, 'Pesanan tidak ditemukan'

        if session.get('role') not in ('admin', 'kasir') and header['id_user'] != session.get('user_id'):
            cursor.close()
            db.close()
            return None, 'Akses ditolak'

        cursor.execute(
            """
                SELECT d.id_menu, m.nama_menu, d.jumlah, d.harga
                FROM tbl_detail_pesanan_haidar d
                JOIN tbl_menu_haidar m ON d.id_menu = m.id_menu
                WHERE d.id_pesanan=%s
            """,
            (id_pesanan,)
        )
        details = cursor.fetchall()
        cursor.close()
        db.close()

        invoice = {
            'id_pesanan': header['id_pesanan'],
            'invoice_no': make_invoice_no(header['id_pesanan'], header['tgl_pesan']),
            'nama_user': header['nama'],
            'tgl_pesan': header['tgl_pesan'],
            'status_pesanan': header['status_pesanan'],
            'metode_pembayaran': header.get('metode_pembayaran') or header.get('metode_bayar') or '-',
            'status_bayar': header.get('status_bayar') or '-',
            'total_harga': header['total_harga'],
            'ongkir': header['ongkir'],
            'detail_items': details
        }
        return invoice, None
    except Error as e:
        try:
            cursor.close()
            db.close()
        except Exception:
            pass
        return None, f'Error database: {e}'


# =====================================================
# INVOICE
# =====================================================

@app.route('/invoice/<int:id_pesanan>')
def invoice_view(id_pesanan):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    invoice, err = fetch_invoice_data(id_pesanan)
    if err:
        flash(err)
        return redirect(url_for('riwayat'))
    return render_template('invoice.html', invoice=invoice)


@app.route('/invoice/<int:id_pesanan>/download')
def invoice_download(id_pesanan):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    invoice, err = fetch_invoice_data(id_pesanan)
    if err:
        flash(err)
        return redirect(url_for('riwayat'))

    lines = []
    lines.append('MakanAja - Bukti Transaksi')
    lines.append(f"Invoice: {invoice['invoice_no']}")
    lines.append(f"Tanggal: {invoice['tgl_pesan']}")
    lines.append(f"Pelanggan: {invoice['nama_user']}")
    lines.append(f"Status: {invoice['status_pesanan']}")
    lines.append(f"Metode Bayar: {invoice['metode_pembayaran']}")
    lines.append(f"Status Bayar: {invoice['status_bayar']}")
    lines.append('-' * 36)
    for item in invoice['detail_items']:
        subtotal = item['jumlah'] * item['harga']
        lines.append(f"{item['nama_menu']} x{item['jumlah']} @Rp {item['harga']:,} = Rp {subtotal:,}")
    lines.append('-' * 36)
    lines.append(f"TOTAL: Rp {invoice['total_harga']:,}")
    content = '\n'.join(lines)

    filename = f"{invoice['invoice_no']}.txt"
    headers = {'Content-Disposition': f'attachment; filename={filename}'}
    return Response(content, mimetype='text/plain; charset=utf-8', headers=headers)

# =====================================================
# KASIR DASHBOARD
# =====================================================

@app.route('/dashboard/kasir')
def dashboard_kasir():
    if 'user_id' not in session or session.get('role') != 'kasir':
        flash('Akses ditolak')
        return redirect(url_for('login'))

    if (
        not ensure_kasir_payment_schema()
        or not ensure_order_tracking_columns()
        or not ensure_delivery_status_column()
    ):
        return "Database tidak bisa diakses"

    db = get_db_connection()
    if db is None:
        return "Database tidak bisa diakses"

    try:
        cursor = db.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT k.id_kategori, k.nama_kategori, COUNT(m.id_menu) as jumlah_menu
            FROM tbl_kategori_haidar k
            LEFT JOIN tbl_menu_haidar m ON k.id_kategori = m.id_kategori AND m.status='tersedia'
            GROUP BY k.id_kategori, k.nama_kategori
            """
        )
        kategori = cursor.fetchall()

        cursor.execute(
            """
            SELECT m.id_menu, m.nama_menu, m.deskripsi, m.harga, m.stok, m.foto,
                   k.nama_kategori
            FROM tbl_menu_haidar m
            LEFT JOIN tbl_kategori_haidar k ON m.id_kategori = k.id_kategori
            WHERE m.status='tersedia' AND (m.stok IS NULL OR m.stok > 0)
            ORDER BY m.id_menu DESC
            """
        )
        buyer_menu = cursor.fetchall()
        for item in buyer_menu:
            item['foto'] = normalize_foto_filename(item.get('foto'))

        incoming_orders = fetch_kasir_online_orders(
            cursor,
            statuses=[
                ORDER_STATUS_WAITING_CONFIRMATION,
                ORDER_STATUS_PROCESSING,
                ORDER_STATUS_READY_TO_SHIP,
                ORDER_STATUS_READY_TO_PICKUP,
            ],
            limit=5,
            newest_first=True
        )

        cursor.close()
        db.close()

        return render_template(
            'dashboard_kasir.html',
            kategori=kategori,
            buyer_menu=buyer_menu,
            incoming_orders=incoming_orders,
            nama=session['nama']
        )

    except Error as e:
        return f"Error database: {e}"

def ensure_kasir_payment_schema():
    """Pastikan skema pembayaran untuk kasir sudah siap sebelum halaman kasir dimuat."""
    ensure_pesanan_payment_column()
    ensure_order_status_schema()
    ensure_order_tracking_columns()
    ensure_delivery_status_column()
    ensure_pembayaran_table()
    ensure_pembayaran_columns()
    ensure_menu_columns()

    db = get_db_connection()
    if db is None:
        return False

    cursor = None
    try:
        cursor = db.cursor()
        cursor.execute(
            """
            SELECT COLUMN_NAME
            FROM information_schema.COLUMNS
            WHERE TABLE_SCHEMA = DATABASE()
              AND TABLE_NAME = 'tbl_pembayaran_haidar'
              AND COLUMN_NAME = 'bukti_pembayaran'
            """
        )
        if not cursor.fetchone():
            cursor.execute(
                "ALTER TABLE tbl_pembayaran_haidar ADD COLUMN bukti_pembayaran VARCHAR(255) DEFAULT NULL AFTER alamat_pengirim"
            )
            cursor.execute(
                "ALTER TABLE tbl_pembayaran_haidar ADD COLUMN status_verifikasi VARCHAR(20) DEFAULT 'pending' AFTER bukti_pembayaran"
            )
            cursor.execute(
                "ALTER TABLE tbl_pembayaran_haidar ADD COLUMN no_rek VARCHAR(50) DEFAULT NULL AFTER status_verifikasi"
            )
            db.commit()
        return True
    except Error as e:
        print(f"Error ensuring cashier payment schema: {e}")
        try:
            db.rollback()
        except Exception:
            pass
        return True
    finally:
        if cursor:
            try:
                cursor.close()
            except Exception:
                pass
        try:
            db.close()
        except Exception:
            pass


def fetch_kasir_online_orders(cursor, statuses=None, limit=None, newest_first=False):
    """Ambil pesanan online, dan opsional memfilter berdasarkan status yang relevan untuk kasir."""
    limit_clause = ""
    if limit is not None:
        try:
            safe_limit = max(1, int(limit))
            limit_clause = f"\n            LIMIT {safe_limit}"
        except (TypeError, ValueError):
            limit_clause = ""

    normalized_statuses = [
        str(status).strip().lower()
        for status in (statuses or [])
        if str(status or '').strip()
    ]
    status_clause = ""
    params = []
    if normalized_statuses:
        placeholders = ', '.join(['%s'] * len(normalized_statuses))
        status_clause = f"\n          AND LOWER(COALESCE(p.status_pesanan, '')) IN ({placeholders})"
        params.extend(normalized_statuses)

    order_direction = "DESC" if newest_first else "ASC"
    query = f"""
        SELECT p.id_pesanan, p.tgl_pesan, p.total_harga, p.status_pesanan,
               p.status_pengiriman, p.kurir_id, p.tipe_pesanan,
               p.tgl_siap_dikirim, p.tgl_dikirim, p.tgl_selesai,
               p.metode_pembayaran, pay.metode_bayar, pay.status_bayar,
               pay.metode_pembayaran AS metode_pembayaran_detail,
               pay.alamat_pengirim, pay.bukti_pembayaran,
               pay.status_verifikasi, pay.no_rek,
               'online' AS jenis_pesanan,
               u.nama AS nama_user, u.telp,
               kurir.nama AS nama_kurir,
               GROUP_CONCAT(CONCAT(m.nama_menu, ' x', d.jumlah) ORDER BY d.id_menu SEPARATOR ', ') AS ringkasan_item
        FROM tbl_pesanan_haidar p
        JOIN tbl_detail_pesanan_haidar d ON p.id_pesanan = d.id_pesanan
        JOIN tbl_menu_haidar m ON d.id_menu = m.id_menu
        JOIN tbl_user_haidar u ON p.id_user = u.id_user
        LEFT JOIN tbl_user_haidar kurir ON kurir.id_user = p.kurir_id
        LEFT JOIN (
            SELECT pb.id_pesanan, pb.metode_bayar, pb.status_bayar,
                   pb.metode_pembayaran, pb.alamat_pengirim,
                   pb.bukti_pembayaran, pb.status_verifikasi, pb.no_rek
            FROM tbl_pembayaran_haidar pb
            JOIN (
                SELECT id_pesanan, MAX(id_pembayaran) AS max_id
                FROM tbl_pembayaran_haidar
                GROUP BY id_pesanan
            ) pbl ON pbl.max_id = pb.id_pembayaran
        ) pay ON pay.id_pesanan = p.id_pesanan
        WHERE 1=1{status_clause}
        GROUP BY p.id_pesanan, p.tgl_pesan, p.total_harga, p.status_pesanan,
                 p.status_pengiriman, p.kurir_id, p.tipe_pesanan, p.tgl_siap_dikirim, p.tgl_dikirim, p.tgl_selesai,
                 p.metode_pembayaran, pay.metode_bayar, pay.status_bayar,
                 pay.metode_pembayaran, pay.alamat_pengirim,
                 pay.bukti_pembayaran, pay.status_verifikasi, pay.no_rek, u.nama, u.telp, kurir.nama
        ORDER BY p.tgl_pesan {order_direction}, p.id_pesanan {order_direction}{limit_clause}
    """
    cursor.execute(query, tuple(params))
    orders = cursor.fetchall()
    for order in orders:
        order['bukti_pembayaran'] = normalize_foto_filename(order.get('bukti_pembayaran'))
        order['status_verifikasi'] = order.get('status_verifikasi') or 'pending'
        order['alamat_pengirim'] = order.get('alamat_pengirim') or ''
        order['no_rek'] = order.get('no_rek') or ''
        order['nama_kurir'] = order.get('nama_kurir') or ''
        order['delivery_stage'] = derive_delivery_stage(order) or map_status_to_delivery_stage(order.get('status_pesanan')) or ''
    return orders


def build_kasir_order_summary(orders):
    """Ringkas pesanan online kasir untuk kondisi aktif maupun riwayat."""
    summary = {
        'total': 0,
        'waiting': 0,
        'processing': 0,
        'ready': 0,
        'delivering': 0,
        'done': 0,
        'canceled': 0,
        'active': 0,
        'history': 0,
    }

    for order in orders or []:
        status = str(order.get('status_pesanan') or '').strip().lower()
        summary['total'] += 1
        if status == ORDER_STATUS_WAITING_CONFIRMATION:
            summary['waiting'] += 1
        elif status == ORDER_STATUS_PROCESSING:
            summary['processing'] += 1
        elif status == ORDER_STATUS_READY_TO_SHIP:
            summary['ready'] += 1
        elif status == ORDER_STATUS_DELIVERING:
            summary['delivering'] += 1
        elif status == ORDER_STATUS_DONE:
            summary['done'] += 1
        elif status == ORDER_STATUS_CANCELED:
            summary['canceled'] += 1

    summary['active'] = summary['waiting'] + summary['processing'] + summary['ready']
    summary['history'] = summary['delivering'] + summary['done'] + summary['canceled']
    return summary


@app.route('/kasir/pesanan-masuk')
def kasir_pesanan_masuk():
    if 'user_id' not in session or session.get('role') != 'kasir':
        flash('Akses ditolak')
        return redirect(url_for('login'))

    if (
        not ensure_kasir_payment_schema()
        or not ensure_order_tracking_columns()
        or not ensure_delivery_status_column()
    ):
        return "Database tidak bisa diakses"

    db = get_db_connection()
    if db is None:
        return "Database tidak bisa diakses"

    try:
        cursor = db.cursor(dictionary=True)
        active_orders = fetch_kasir_online_orders(
            cursor,
            statuses=[
                ORDER_STATUS_WAITING_CONFIRMATION,
                ORDER_STATUS_PROCESSING,
                ORDER_STATUS_READY_TO_SHIP,
                ORDER_STATUS_READY_TO_PICKUP,
                ORDER_STATUS_DELIVERING,
            ],
            newest_first=True
        )
        history_orders = fetch_kasir_online_orders(
            cursor,
            statuses=[
                ORDER_STATUS_DELIVERING,
                ORDER_STATUS_DONE,
                ORDER_STATUS_CANCELED,
            ],
            newest_first=True
        )
        order_summary = build_kasir_order_summary(active_orders + history_orders)
        cursor.close()
        db.close()

        return render_template(
            'kasir_pesanan_masuk.html',
            active_orders=active_orders,
            history_orders=history_orders,
            order_summary=order_summary,
            nama=session['nama']
        )
    except Error as e:
        return f"Error database: {e}"


@app.route('/kasir/laporan')
def kasir_laporan_page():
    if 'user_id' not in session or session.get('role') != 'kasir':
        flash('Akses ditolak')
        return redirect(url_for('login'))

    if not ensure_kasir_payment_schema():
        return "Database tidak bisa diakses"

    db = get_db_connection()
    if db is None:
        return "Database tidak bisa diakses"

    try:
        report_filters = resolve_report_filters(request.args)
        report_date_clause, report_date_params = build_date_filter_clause(
            'p.tgl_pesan',
            report_filters.get('start_date'),
            report_filters.get('end_date')
        )

        cursor = db.cursor(dictionary=True)
        report_sales_rows, report_sales_subtotal = fetch_sales_report_rows(
            cursor,
            report_date_clause,
            report_date_params,
            excluded_statuses=[ORDER_STATUS_CANCELED, ORDER_STATUS_WAITING_CONFIRMATION]
        )

        total_item_terjual = sum(int(row.get('jumlah') or 0) for row in report_sales_rows)
        total_transaksi = len({row.get('id_pesanan') for row in report_sales_rows if row.get('id_pesanan') is not None})
        report_period_display = build_report_period_display(report_filters)
        report_date_range = build_report_date_range(report_filters, report_sales_rows)
        report_signature = {
            'created_by': session.get('nama') or 'Petugas',
            'role_label': ROLE_LABELS.get(session.get('role'), 'Petugas'),
            'generated_on': format_date_indonesian(date.today()),
        }
        report_identity = {
            'title': 'Laporan Penjualan Kasir',
            'store_name': 'Idarlicious Food',
            'store_caption': 'Data penjualan yang sudah tercatat dan dapat difilter oleh kasir.',
            'period_label': report_period_display,
            'logo_path': 'branding/idarlicious-report-logo.jpeg',
            'from_label': report_date_range.get('from_label'),
            'to_label': report_date_range.get('to_label'),
        }

        cursor.close()
        db.close()

        return render_template(
            'kasir_laporan.html',
            report_filters=report_filters,
            report_sales_rows=report_sales_rows,
            report_sales_subtotal=report_sales_subtotal,
            report_signature=report_signature,
            report_identity=report_identity,
            nama=session['nama'],
            kasir_summary={
                'total_transaksi': total_transaksi,
                'total_item_terjual': total_item_terjual,
                'subtotal': report_sales_subtotal,
            }
        )
    except Error as e:
        return f"Error database: {e}"


# =====================================================
# KASIR PAYMENT VERIFICATION
# =====================================================

@app.route('/kasir/verify_payment/<int:id_pesanan>', methods=['POST'])
def verify_payment(id_pesanan):
    if 'user_id' not in session or session.get('role') != 'kasir':
        flash('Akses ditolak')
        return redirect(url_for('login'))
    
    action = request.form.get('action')  # 'approve' or 'reject'
    if action not in ['approve', 'reject']:
        flash('Action tidak valid')
        return redirect(url_for('kasir_pesanan_masuk'))
    
    if not ensure_kasir_payment_schema():
        flash('Database tidak bisa diakses')
        return redirect(url_for('kasir_pesanan_masuk'))

    db = get_db_connection()
    if db is None:
        flash('Database tidak bisa diakses')
        return redirect(url_for('kasir_pesanan_masuk'))
    
    try:
        cursor = db.cursor(dictionary=True)
        db.start_transaction()
        
        # Ambil data pembayaran
        cursor.execute(
            """
            SELECT id_pembayaran, id_pesanan, status_verifikasi
            FROM tbl_pembayaran_haidar
            WHERE id_pesanan = %s
            ORDER BY id_pembayaran DESC
            LIMIT 1
            """,
            (id_pesanan,)
        )
        payment = cursor.fetchone()
        
        if not payment:
            db.rollback()
            cursor.close()
            db.close()
            flash('Data pembayaran tidak ditemukan')
            return redirect(url_for('kasir_pesanan_masuk'))
        
        if action == 'approve':
            # Perbarui pembayaran menjadi sudah terverifikasi
            cursor.execute(
                """
                UPDATE tbl_pembayaran_haidar
                SET status_verifikasi = 'valid', status_bayar = 'sudah bayar'
                WHERE id_pembayaran = %s
                """,
                (payment['id_pembayaran'],)
            )
            # Ubah status pesanan menjadi 'diproses'
            assignments, params = build_order_status_update(ORDER_STATUS_PROCESSING)
            params.append(id_pesanan)
            cursor.execute(
                f"""
                UPDATE tbl_pesanan_haidar
                SET {', '.join(assignments)}
                WHERE id_pesanan = %s
                """,
                tuple(params)
            )
            message = f'Pembayaran pesanan #{id_pesanan} berhasil diverifikasi'
        else:  # reject
            # Mark payment as invalid
            cursor.execute(
                """
                UPDATE tbl_pembayaran_haidar
                SET status_verifikasi = 'invalid', status_bayar = 'ditolak'
                WHERE id_pembayaran = %s
                """,
                (payment['id_pembayaran'],)
            )
            # Ubah status pesanan menjadi 'dibatalkan'
            assignments, params = build_order_status_update(ORDER_STATUS_CANCELED)
            params.append(id_pesanan)
            cursor.execute(
                f"""
                UPDATE tbl_pesanan_haidar
                SET {', '.join(assignments)}
                WHERE id_pesanan = %s
                """,
                tuple(params)
            )
            message = f'Pembayaran pesanan #{id_pesanan} ditolak'
        
        db.commit()
        cursor.close()
        db.close()
        flash(message)
        return redirect(url_for('kasir_pesanan_masuk'))
    
    except Error as e:
        try:
            db.rollback()
        except Exception:
            pass
        cursor.close()
        db.close()
        flash(f'Error verifikasi pembayaran: {e}')
        return redirect(url_for('kasir_pesanan_masuk'))


@app.route('/kasir/update_order_status/<int:id_pesanan>', methods=['POST'])
def kasir_update_order_status(id_pesanan):
    if 'user_id' not in session or session.get('role') != 'kasir':
        flash('Akses ditolak')
        return redirect(url_for('login'))

    action = (request.form.get('action') or '').strip().lower()
    if action != 'mark_ready':
        flash('Aksi kasir tidak valid')
        return redirect(url_for('kasir_pesanan_masuk'))

    if not ensure_kasir_payment_schema() or not ensure_delivery_status_column():
        flash('Database tidak bisa diakses')
        return redirect(url_for('kasir_pesanan_masuk'))

    db = get_db_connection()
    if db is None:
        flash('Database tidak bisa diakses')
        return redirect(url_for('kasir_pesanan_masuk'))

    cursor = None
    try:
        cursor = db.cursor(dictionary=True)
        db.start_transaction()
        cursor.execute(
            """
            SELECT id_pesanan, status_pesanan
            FROM tbl_pesanan_haidar
            WHERE id_pesanan=%s
            FOR UPDATE
            """,
            (id_pesanan,)
        )
        order = cursor.fetchone()
        if not order:
            db.rollback()
            flash('Pesanan tidak ditemukan')
            return redirect(url_for('kasir_pesanan_masuk'))

        if (order.get('status_pesanan') or '').strip().lower() != ORDER_STATUS_PROCESSING:
            db.rollback()
            flash('Pesanan ini belum siap dikirim ke kurir')
            return redirect(url_for('kasir_pesanan_masuk'))

        cursor.execute(
            """
            SELECT tipe_pesanan
            FROM tbl_pesanan_haidar
            WHERE id_pesanan=%s
            """,
            (id_pesanan,)
        )
        order_type_row = cursor.fetchone()
        order_type = (order_type_row.get('tipe_pesanan') or '').strip().lower() if order_type_row else 'delivery'

        if order_type == 'pickup':
            assignments, params = build_order_status_update(ORDER_STATUS_READY_TO_PICKUP)
            params.append(id_pesanan)
            cursor.execute(
                f"""
                UPDATE tbl_pesanan_haidar
                SET {', '.join(assignments)}
                WHERE id_pesanan=%s
                """,
                tuple(params)
            )
            db.commit()
            flash(f'Pesanan #{id_pesanan} siap diambil oleh pelanggan')
        else:
            assignments, params = build_order_status_update(ORDER_STATUS_READY_TO_SHIP)
            params.append(id_pesanan)
            cursor.execute(
                f"""
                UPDATE tbl_pesanan_haidar
                SET {', '.join(assignments)}
                WHERE id_pesanan=%s
                """,
                tuple(params)
            )
            db.commit()

            kurir = assign_order_to_available_kurir(id_pesanan)
            if kurir:
                flash(f'Pesanan #{id_pesanan} otomatis diberikan ke kurir {kurir["nama"]} dan status diubah menjadi dikirim')
            else:
                flash(f'Pesanan #{id_pesanan} siap dikirim dan menunggu kurir tersedia')
        return redirect(url_for('kasir_pesanan_masuk'))
    except Error as e:
        try:
            db.rollback()
        except Exception:
            pass
        flash(f'Gagal memperbarui pesanan: {e}')
        return redirect(url_for('kasir_pesanan_masuk'))
    finally:
        if cursor:
            try:
                cursor.close()
            except Exception:
                pass
        try:
            db.close()
        except Exception:
            pass


# =====================================================
# KURIR DASHBOARD
# =====================================================

@app.route('/dashboard/kurir')
def dashboard_kurir():
    if 'user_id' not in session or session.get('role') != 'kurir':
        flash('Akses ditolak')
        return redirect(url_for('login'))

    ensure_pesanan_payment_column()
    ensure_order_status_schema()
    ensure_order_tracking_columns()
    ensure_pembayaran_table()
    ensure_pembayaran_columns()
    if not ensure_order_ongkir_column() or not ensure_delivery_status_column() or not ensure_kurir_columns():
        return "Database tidak bisa diakses"
    db = get_db_connection()
    if db is None:
        return "Database tidak bisa diakses"

    try:
        cursor = db.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT status_kurir
            FROM tbl_user_haidar
            WHERE id_user=%s
            """,
            (session['user_id'],)
        )
        row = cursor.fetchone()
        session['status_kurir'] = (row.get('status_kurir') or 'tersedia') if row else 'tersedia'

        waiting_for_courier = fetch_kurir_orders(cursor, kurir_id=None)
        my_orders = fetch_kurir_orders(cursor, kurir_id=session['user_id'])
        delivering_orders = [o for o in my_orders if o.get('delivery_stage') == 'sedang di antar']
        completed_deliveries = [o for o in my_orders if o.get('delivery_stage') == 'selesai']

        completed_deliveries.sort(
            key=lambda row: (
                row.get('tgl_pesan').timestamp() if hasattr(row.get('tgl_pesan'), 'timestamp') else 0,
                row.get('id_pesanan') or 0
            ),
            reverse=True
        )

        cursor.close()
        db.close()

        return render_template(
            'dashboard_kurir.html',
            waiting_for_courier=waiting_for_courier,
            delivering_orders=delivering_orders,
            completed_deliveries=completed_deliveries,
            nama=session['nama']
        )

    except Error as e:
        return f"Error database: {e}"

def ensure_delivery_status_column():
    """Pastikan tabel pesanan memiliki kolom tahap pengiriman kurir."""
    db = get_db_connection()
    if db is None:
        return False

    cursor = None
    try:
        cursor = db.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT COLUMN_NAME
            FROM information_schema.COLUMNS
            WHERE TABLE_SCHEMA = DATABASE()
              AND TABLE_NAME = 'tbl_pesanan_haidar'
              AND COLUMN_NAME = 'status_pengiriman'
            LIMIT 1
            """
        )
        exists = cursor.fetchone()
        cursor.close()

        cursor = db.cursor()
        if not exists:
            cursor.execute(
                "ALTER TABLE tbl_pesanan_haidar ADD COLUMN status_pengiriman VARCHAR(30) NULL AFTER status_pesanan"
            )

        cursor.execute(
            """
            UPDATE tbl_pesanan_haidar
            SET status_pengiriman = 'menunggu kurir'
            WHERE status_pesanan = %s
              AND (status_pengiriman IS NULL OR status_pengiriman = '')
            """,
            (ORDER_STATUS_READY_TO_SHIP,)
        )
        cursor.execute(
            """
            UPDATE tbl_pesanan_haidar
            SET status_pengiriman = 'sedang di antar'
            WHERE status_pesanan = %s
              AND (status_pengiriman IS NULL OR status_pengiriman = '')
            """,
            (ORDER_STATUS_DELIVERING,)
        )
        cursor.execute(
            """
            UPDATE tbl_pesanan_haidar
            SET status_pengiriman = 'selesai'
            WHERE status_pesanan = %s
              AND (status_pengiriman IS NULL OR status_pengiriman = '')
            """,
            (ORDER_STATUS_DONE,)
        )
        cursor.execute(
            """
            UPDATE tbl_pesanan_haidar
            SET status_pengiriman = NULL
            WHERE status_pesanan IN (%s, %s)
            """,
            (ORDER_STATUS_WAITING_CONFIRMATION, ORDER_STATUS_PROCESSING)
        )
        db.commit()
        return True
    except Error as e:
        print(f"Error memastikan status pengiriman: {e}")
        try:
            db.rollback()
        except Exception:
            pass
        return False
    finally:
        if cursor:
            try:
                cursor.close()
            except Exception:
                pass
        try:
            db.close()
        except Exception:
            pass


def ensure_order_type_column():
    """Tambahkan kolom tipe_pesanan ke tabel pesanan."""
    db = get_db_connection()
    if db is None:
        return False
    
    cursor = None
    try:
        cursor = db.cursor(dictionary=True)
        cursor.execute("""
            SELECT COLUMN_NAME FROM information_schema.COLUMNS
            WHERE TABLE_SCHEMA = DATABASE()
              AND TABLE_NAME = 'tbl_pesanan_haidar'
              AND COLUMN_NAME = 'tipe_pesanan'
            LIMIT 1
        """)
        if not cursor.fetchone():
            cursor.close()
            cursor = db.cursor()
            cursor.execute("""
                ALTER TABLE tbl_pesanan_haidar 
                ADD COLUMN tipe_pesanan VARCHAR(10) DEFAULT 'delivery' AFTER status_pesanan
            """)
            db.commit()
        return True
    except Error as e:
        print(f"ensure_order_type_column ERROR: {e}")
        try:
            db.rollback()
        except Exception:
            pass
        return False
    finally:
        if cursor:
            try:
                cursor.close()
            except Exception:
                pass
        try:
            db.close()
        except Exception:
            pass


def ensure_order_ongkir_column():
    """Tambahkan kolom ongkir ke tabel pesanan jika belum ada."""
    db = get_db_connection()
    if db is None:
        return False
    
    cursor = None
    try:
        cursor = db.cursor(dictionary=True)
        cursor.execute("""
            SELECT COLUMN_NAME FROM information_schema.COLUMNS
            WHERE TABLE_SCHEMA = DATABASE()
              AND TABLE_NAME = 'tbl_pesanan_haidar'
              AND COLUMN_NAME = 'ongkir'
            LIMIT 1
        """)
        if not cursor.fetchone():
            cursor.close()
            cursor = db.cursor()
            cursor.execute("""
                ALTER TABLE tbl_pesanan_haidar 
                ADD COLUMN ongkir INT DEFAULT 0 AFTER total_harga
            """)
            db.commit()
        return True
    except Error as e:
        print(f"ensure_order_ongkir_column ERROR: {e}")
        try:
            db.rollback()
        except Exception:
            pass
        return False
    finally:
        if cursor:
            try:
                cursor.close()
            except Exception:
                pass
        try:
            db.close()
        except Exception:
            pass


def hitung_ongkir(alamat_tujuan):
    """Hitung ongkir berdasarkan kata kunci di alamat tujuan.
    
    Args:
        alamat_tujuan: string alamat lengkap pelanggan
    
    Returns:
        dict: {'jarak': int, 'ongkir': int}
    """
    if not alamat_tujuan:
        return {'jarak': 0, 'ongkir': 0}
    
    alamat_lower = alamat_tujuan.lower()
    jarak = DEFAULT_JARAK  # Default paling jauh
    
    # Cek kata kunci area satu per satu
    for keyword, km in AREA_JARAK:
        if keyword in alamat_lower:
            jarak = km
            break
    
    ongkir = jarak * ONGKIR_PER_KM
    if ongkir < MIN_ONGKIR:
        ongkir = MIN_ONGKIR
    
    return {'jarak': jarak, 'ongkir': ongkir}


def derive_delivery_stage(order):
    """Konversi baris pesanan menjadi tahap pengiriman kurir."""
    stage = (order.get('status_pengiriman') or '').strip().lower()
    status_pesanan = (order.get('status_pesanan') or '').strip().lower()

    if status_pesanan == ORDER_STATUS_DONE or stage == 'selesai':
        return 'selesai'
    if status_pesanan == ORDER_STATUS_DELIVERING or stage == 'sedang di antar':
        return 'sedang di antar'
    if status_pesanan == ORDER_STATUS_READY_TO_SHIP or stage == 'menunggu kurir':
        return 'menunggu kurir'
    return ''


def fetch_kurir_orders(cursor, kurir_id=None):
    """Ambil pesanan yang terkait dengan kurir tertentu."""
    base_query = """
        SELECT p.id_pesanan, p.tgl_pesan, p.total_harga, p.ongkir, p.status_pesanan, 
               p.status_pengiriman, p.kurir_id, p.tipe_pesanan,
               p.tgl_siap_dikirim, p.tgl_dikirim, p.tgl_selesai,
               p.metode_pembayaran, pay.metode_bayar, pay.status_bayar,
               u.nama AS nama_user, u.telp, pay.alamat_pengirim,
               GROUP_CONCAT(CONCAT(m.nama_menu, ' x', d.jumlah) ORDER BY d.id_menu SEPARATOR ', ') AS ringkasan_item
        FROM tbl_pesanan_haidar p
        JOIN tbl_detail_pesanan_haidar d ON p.id_pesanan = d.id_pesanan
        JOIN tbl_menu_haidar m ON d.id_menu = m.id_menu
        JOIN tbl_user_haidar u ON p.id_user = u.id_user
        LEFT JOIN (
            SELECT pb.id_pesanan, pb.metode_bayar, pb.status_bayar, pb.alamat_pengirim
            FROM tbl_pembayaran_haidar pb
            JOIN (
                SELECT id_pesanan, MAX(id_pembayaran) AS max_id
                FROM tbl_pembayaran_haidar
                GROUP BY id_pesanan
            ) pbl ON pbl.max_id = pb.id_pembayaran
        ) pay ON pay.id_pesanan = p.id_pesanan
        WHERE 1=1
    """

    params = []
    if kurir_id is not None:
        base_query += " AND p.kurir_id = %s"
        params.append(kurir_id)
    else:
        base_query += """ AND p.status_pesanan = %s
                          AND p.kurir_id IS NULL"""
        params.append(ORDER_STATUS_READY_TO_SHIP)

    base_query += """
        GROUP BY p.id_pesanan, p.tgl_pesan, p.total_harga, p.ongkir, p.status_pesanan, 
                 p.status_pengiriman, p.kurir_id, p.tgl_siap_dikirim, p.tgl_dikirim, 
                 p.tgl_selesai, p.metode_pembayaran, pay.metode_bayar, pay.status_bayar, 
                 pay.alamat_pengirim, u.nama, u.telp
        ORDER BY p.tgl_pesan ASC, p.id_pesanan ASC
        LIMIT 200
    """

    cursor.execute(base_query, tuple(params))
    orders = cursor.fetchall()

    for order in orders:
        order['delivery_stage'] = derive_delivery_stage(order)
        order['alamat_pengirim'] = order.get('alamat_pengirim') or '-'
        order['telp'] = order.get('telp') or '-'

    return orders


@app.route('/kurir/update_status', methods=['POST'])
def kurir_update_status():
    if 'user_id' not in session or session.get('role') != 'kurir':
        flash('Akses ditolak')
        return redirect(url_for('login'))

    ensure_order_tracking_columns()
    ensure_kurir_columns()
    if not ensure_delivery_status_column():
        flash('Database tidak bisa diakses')
        return redirect(url_for('dashboard_kurir'))

    id_pesanan = request.form.get('id_pesanan')
    action = (request.form.get('action') or '').strip().lower()
    if not id_pesanan or action not in {'start_delivery', 'complete_delivery'}:
        flash('Data pengiriman tidak valid')
        return redirect(url_for('dashboard_kurir'))

    db = get_db_connection()
    if db is None:
        flash('Database tidak bisa diakses')
        return redirect(url_for('dashboard_kurir'))

    cursor = None
    try:
        cursor = db.cursor(dictionary=True)
        db.start_transaction()
        cursor.execute(
            """
            SELECT id_pesanan, status_pesanan, status_pengiriman
            FROM tbl_pesanan_haidar
            WHERE id_pesanan=%s
            FOR UPDATE
            """,
            (id_pesanan,)
        )
        order = cursor.fetchone()
        if not order:
            db.rollback()
            flash('Pesanan tidak ditemukan')
            return redirect(url_for('dashboard_kurir'))

        current_stage = derive_delivery_stage(order)
        if action == 'start_delivery':
            if current_stage != 'menunggu kurir':
                db.rollback()
                flash('Pesanan ini tidak bisa dipindahkan ke sedang di antar')
                return redirect(url_for('dashboard_kurir'))

            cursor.execute(
                """
                SELECT status_kurir
                FROM tbl_user_haidar
                WHERE id_user=%s
                FOR UPDATE
                """,
                (session['user_id'],)
            )
            user_row = cursor.fetchone()
            if user_row and (user_row.get('status_kurir') or '').strip().lower() in ('sedang mengantar', 'assigned'):
                db.rollback()
                flash('Anda sedang mengantar pesanan lain, selesaikan terlebih dahulu')
                return redirect(url_for('dashboard_kurir'))

            cursor.execute(
                """
                UPDATE tbl_user_haidar
                SET status_kurir = 'sedang mengantar'
                WHERE id_user = %s
                """,
                (session['user_id'],)
            )
            assignments, params = build_order_status_update(
                ORDER_STATUS_DELIVERING,
                kurir_id=session.get('user_id')
            )
            params.append(id_pesanan)
            cursor.execute(
                f"""
                UPDATE tbl_pesanan_haidar
                SET {', '.join(assignments)}
                WHERE id_pesanan=%s
                """,
                tuple(params)
            )
            session['status_kurir'] = 'sedang mengantar'
            message = f'Pesanan #{id_pesanan} sekarang sedang di antar'
        else:
            if current_stage != 'sedang di antar':
                db.rollback()
                flash('Pesanan ini tidak bisa diselesaikan')
                return redirect(url_for('dashboard_kurir'))

            assignments, params = build_order_status_update(ORDER_STATUS_DONE)
            params.append(id_pesanan)
            cursor.execute(
                f"""
                UPDATE tbl_pesanan_haidar
                SET {', '.join(assignments)}
                WHERE id_pesanan=%s
                """,
                tuple(params)
            )
            cursor.execute(
                """
                UPDATE tbl_user_haidar
                SET status_kurir = 'tersedia'
                WHERE id_user = %s
                """,
                (session['user_id'],)
            )
            cursor.execute(
                """
                SELECT p.id_pesanan
                FROM tbl_pesanan_haidar p
                WHERE p.status_pesanan = %s
                  AND p.kurir_id IS NULL
                ORDER BY p.tgl_siap_dikirim ASC, p.id_pesanan ASC
                LIMIT 1
                """,
                (ORDER_STATUS_READY_TO_SHIP,)
            )
            waiting_order = cursor.fetchone()
            if waiting_order:
                cursor.execute(
                    """
                    UPDATE tbl_user_haidar
                    SET status_kurir = 'sedang mengantar'
                    WHERE id_user = %s
                    """,
                    (session['user_id'],)
                )
                assignments, params = build_order_status_update(
                    ORDER_STATUS_DELIVERING,
                    kurir_id=session['user_id']
                )
                params.append(waiting_order['id_pesanan'])
                cursor.execute(
                    f"""UPDATE tbl_pesanan_haidar SET {', '.join(assignments)} WHERE id_pesanan=%s""",
                    tuple(params)
                )
                session['status_kurir'] = 'sedang mengantar'
                message = (
                    f'Pesanan #{id_pesanan} selesai dan pesanan #{waiting_order["id_pesanan"]} '
                    'otomatis diberikan ke Anda'
                )
            else:
                session['status_kurir'] = 'tersedia'
                message = f'Pesanan #{id_pesanan} berhasil diselesaikan'

        db.commit()
        flash(message)
        return redirect(url_for('dashboard_kurir'))
    except Error as e:
        try:
            db.rollback()
        except Exception:
            pass
        flash(f'Gagal memperbarui status pengiriman: {e}')
        return redirect(url_for('dashboard_kurir'))
    finally:
        if cursor:
            try:
                cursor.close()
            except Exception:
                pass
        try:
            db.close()
        except Exception:
            pass


# =====================================================
# LOGOUT
# =====================================================

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))
if __name__ == '__main__':
    app.run(debug=True, port=8080 )
