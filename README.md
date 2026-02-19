# Transfer Data to Database Tables

A Python script for importing JSON-based building/floor layout data (nodes and edges) into SQL Server database tables. This tool reads node and edge data from JSON files and transfers them to the VAVI database schema.

## 📋 Overview

This project imports spatial data representing building layouts (places, nodes, and connections) from JSON files into a SQL Server database. It's designed to work with the VAVI database schema and handles the mapping of JSON identifiers to database GUIDs.

## ✨ Features

- **JSON Data Import**: Reads node and edge data from JSON files
- **Database Integration**: Connects to SQL Server using pyodbc
- **Transaction Support**: Ensures data integrity with commit/rollback functionality
- **UUID Generation**: Automatically generates GUIDs for database records
- **Error Handling**: Comprehensive error handling with detailed logging
- **SQL Injection Protection**: Uses parameterized queries for safe database operations

## 🛠️ Requirements

- Python 3.x
- SQL Server (with VAVI database)
- ODBC Driver 18 for SQL Server (or compatible version)
- Python packages:
  - `pyodbc`
  - `uuid` (built-in)

## 📦 Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd transferDataToDatabaseTables
```

2. Install required Python packages:
```bash
pip install pyodbc
```

3. Ensure you have the ODBC Driver for SQL Server installed on your system.

## ⚙️ Configuration

Before running the script, configure the database connection settings in `dataTransferVAVI/importer.py`:

```python
SERVER = 'localhost'  # Your SQL Server instance
DATABASE = 'VAVI'     # Database name
DRIVER = '{ODBC Driver 18 for SQL Server}'  # Your ODBC driver
```

### File Paths

The script expects the following JSON files in the same directory:
- `nodes.json` - Contains place/node data
- `edges.json` - Contains edge/connection data

## 🚀 Usage

1. Ensure your JSON files (`nodes.json` and `edges.json`) are in the `dataTransferVAVI/` directory.

2. Run the script:
```bash
cd dataTransferVAVI
python importer.py
```

3. The script will:
   - Read and validate JSON files
   - Connect to the SQL Server database
   - Import nodes into `Place` and `Node` tables
   - Import edges into `Edge` table
   - Commit the transaction on success, or rollback on error

## 📁 Project Structure

```
transferDataToDatabaseTables/
├── dataTransferVAVI/
│   ├── importer.py      # Main import script
│   ├── nodes.json       # Node/place data
│   └── edges.json       # Edge/connection data
└── README.md            # This file
```

## 📊 Data Schema

### JSON Format

**nodes.json** structure:
```json
{
  "id": "unique_node_id",
  "name": "Place Name",
  "type": "lab|office|classroom|warehouse|connection",
  "pos": [x, y, z],
  "floor": 1
}
```

**edges.json** structure:
```json
{
  "source": "source_node_id",
  "target": "target_node_id",
  "distance": 2.1,
  "type": "corridor|other"
}
```

### Database Tables

- **Place**: Stores place information (PlaceID, BlockID, PlaceType, Floor, PlaceName)
- **Node**: Stores node coordinates (NodeID, PlaceID, PositionX, PositionY, PositionZ)
- **Edge**: Stores connections between nodes (EdgeID, EdgeType, SourceNodeID, TargetNodeID, Distance)

## 🔒 Security

- Uses parameterized SQL queries to prevent SQL injection
- Supports Windows Authentication (Trusted_Connection)
- Transaction-based operations ensure data consistency

## ⚠️ Error Handling

The script includes comprehensive error handling:
- Validates JSON file existence
- Checks for required fields in JSON data
- Handles database connection errors
- Rolls back transactions on errors
- Provides detailed error messages

## 📝 Notes

- The script uses a fixed BlockID (`64a9a902-fdab-4cc5-91b0-6444bf23b6ec`) for all places
- Original JSON IDs are mapped to new GUIDs generated for database records
- Missing or invalid data entries are skipped with warning messages

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📄 License

[Specify your license here]

## 👤 Author

[Your name/contact information]

---

**Note**: Make sure your SQL Server is running and accessible before executing the script. The database schema (Place, Node, Edge tables) must exist in your VAVI database.
