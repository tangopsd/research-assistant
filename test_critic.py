from db import connect
from critic import critique

db = connect()
query_id, draft = db.execute(
    "SELECT query_id, output_text FROM agent_outputs "
    "WHERE agent_name = 'synthesis' ORDER BY id DESC LIMIT 1"
).fetchone()
db.close()

fake = "\n* Vector databases are always 100 times faster than SQL databases [4]."
print(critique(query_id, draft + fake))
