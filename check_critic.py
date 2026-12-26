from db import connect
from critic import critique

db = connect()
query_id, draft = db.execute(
    "SELECT query_id, output_text FROM agent_outputs "
    "WHERE agent_name = 'synthesis' ORDER BY id DESC LIMIT 1"
).fetchone()
db.close()

print(critique(query_id, draft))