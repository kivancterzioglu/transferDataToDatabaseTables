import json
import uuid
import pyodbc
import os
import sys

# --- AYARLAR ---
NODES_JSON_PATH = "nodes.json"
EDGES_JSON_PATH = "edges.json"

# SQL Server Bağlantı Bilgileri
# C# kodundaki: "Server=CEYDAK;Database=VAVI;Trusted_Connection=True;TrustServerCertificate=True;"
SERVER = 'localhost'  # Kendi bilgisayarında ise '.' veya 'localhost' veya '.\SQLEXPRESS' yapabilirsin.
DATABASE = 'VAVI'
DRIVER = '{ODBC Driver 18 for SQL Server}' # Bilgisayarında yüklü olan sürücü.

# Sabit Blok ID (C# kodundan alındı)
FIXED_BLOK_ID = uuid.UUID("64a9a902-fdab-4cc5-91b0-6444bf23b6ec")

def get_connection_string():
    return f'DRIVER={DRIVER};SERVER={SERVER};DATABASE={DATABASE};Trusted_Connection=yes;TrustServerCertificate=yes;'

def main():
    print("VaviJsonImporter Python versiyonu başlatılıyor...")

    # 1. JSON Dosyalarını Oku
    if not os.path.exists(NODES_JSON_PATH):
        print(f"Hata: '{NODES_JSON_PATH}' bulunamadı.")
        return

    if not os.path.exists(EDGES_JSON_PATH):
        print(f"Hata: '{EDGES_JSON_PATH}' bulunamadı.")
        return

    try:
        print(f"Node JSON okunuyor: '{NODES_JSON_PATH}'...")
        with open(NODES_JSON_PATH, 'r', encoding='utf-8') as f:
            place_nodes = json.load(f)

        print(f"Edge JSON okunuyor: '{EDGES_JSON_PATH}'...")
        with open(EDGES_JSON_PATH, 'r', encoding='utf-8') as f:
            edges = json.load(f)

        print(f"{len(place_nodes)} node ve {len(edges)} edge okundu.")

        # 2. Veritabanı Bağlantısı ve Transaction
        conn_str = get_connection_string()
        print(f"Veritabanına bağlanılıyor: {SERVER} -> {DATABASE}")
        
        # pyodbc'de autocommit=False transaction başlatmak demektir.
        with pyodbc.connect(conn_str, autocommit=False) as conn:
            cursor = conn.cursor()
            
            try:
                # Orijinal JSON "id"sinden oluşturulan GUID "NodeID"ye haritalama
                # C#: Dictionary<string, Guid> nodeIdMap
                node_id_map = {}

                # SQL Sorguları (Parametreli - SQL Injection korumalı)
                insert_place_sql = """
                    INSERT INTO Place (PlaceID, BlockID, PlaceType, Floor, PlaceName)
                    VALUES (?, ?, ?, ?, ?);
                """

                insert_node_sql = """
                    INSERT INTO Node (NodeID, PlaceID, PositionX, PositionY, PositionZ)
                    VALUES (?, ?, ?, ?, ?);
                """

                insert_edge_sql = """
                    INSERT INTO Edge (EdgeID, EdgeType, SourceNodeID, TargetNodeID, Distance)
                    VALUES (?, ?, ?, ?, ?);
                """

                # 3. Places & Nodes Ekleme
                place_insert_count = 0
                node_insert_count = 0

                for pn in place_nodes:
                    original_id = pn.get('id')
                    
                    if not original_id:
                        print("Hata: 'id'si olmayan node atlanıyor.")
                        continue
                    
                    pos = pn.get('pos')
                    if not pos or len(pos) < 3:
                        print(f"Hata: '{original_id}' node'u geçersiz 'pos' dizisi nedeniyle atlanıyor.")
                        continue

                    # Yeni GUID'ler oluştur
                    place_id = uuid.uuid4()
                    node_id = uuid.uuid4()

                    # Değerleri hazırla (None kontrolü C# null kontrolüne eşdeğerdir)
                    place_type = pn.get('type') # None dönerse DBNull olur
                    floor = pn.get('floor')
                    place_name = pn.get('name')

                    # Konum değerleri
                    pos_x = pos[0]
                    pos_y = pos[1]
                    pos_z = pos[2]

                    # Place tablosuna ekle
                    cursor.execute(insert_place_sql, (place_id, FIXED_BLOK_ID, place_type, floor, place_name))
                    
                    # Node tablosuna ekle
                    cursor.execute(insert_node_sql, (node_id, place_id, pos_x, pos_y, pos_z))

                    # Map'e kaydet
                    node_id_map[original_id] = node_id
                    
                    place_insert_count += 1
                    node_insert_count += 1
                    print(f"Eklendi: '{original_id}' -> NodeID={node_id}, PlaceID={place_id}")

                print(f"{place_insert_count} Place kaydı ve {node_insert_count} Node kaydı eklendi.")

                # 4. Edges Ekleme
                edge_insert_count = 0
                edge_skip_count = 0

                for edge in edges:
                    source = edge.get('source')
                    target = edge.get('target')

                    if not source or not target:
                        print("Kaynak veya hedefi eksik olan edge atlanıyor.")
                        edge_skip_count += 1
                        continue

                    # Map'ten NodeID'leri bul
                    source_node_id = node_id_map.get(source)
                    target_node_id = node_id_map.get(target)

                    if not source_node_id:
                        print(f"Edge atlanıyor: kaynak node '{source}' bulunamadı.")
                        edge_skip_count += 1
                        continue
                    
                    if not target_node_id:
                        print(f"Edge atlanıyor: hedef node '{target}' bulunamadı.")
                        edge_skip_count += 1
                        continue

                    edge_id = uuid.uuid4()
                    edge_type = edge.get('type')
                    distance = edge.get('distance')

                    # Edge tablosuna ekle
                    cursor.execute(insert_edge_sql, (edge_id, edge_type, source_node_id, target_node_id, distance))
                    
                    edge_insert_count += 1
                    print(f"Edge eklendi: {source} -> {target} (EdgeID={edge_id})")

                print(f"{edge_insert_count} Edge kaydı eklendi. {edge_skip_count} edge atlandı.")

                # 5. Transaction Commit
                conn.commit()
                print("Transaction başarıyla işlendi (COMMIT).")
                print("VaviJsonImporter tamamlandı.")

            except Exception as e:
                # Hata durumunda Rollback
                print("İçe aktarma sırasında hata oluştu. Transaction geri alınıyor (ROLLBACK)...")
                conn.rollback()
                print("Hata Detayı:")
                print(e)

    except pyodbc.Error as ex:
        print("Veritabanı bağlantı hatası veya genel SQL hatası:")
        print(ex)
    except Exception as ex_outer:
        print("Beklenmeyen hata:")
        print(ex_outer)
    
    input("Çıkmak için bir tuşa basın (Enter)...")

if __name__ == "__main__":
    main()