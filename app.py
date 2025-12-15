from flask import Flask, render_template, request, jsonify
from arango import ArangoClient

app = Flask(__name__)

# client = ArangoClient(hosts='http://arangodb:8529')
client = ArangoClient(hosts='http://localhost:8529')

sys_db = client.db('_system', username='root', password='root')

def init_db():
    if not sys_db.has_collection('empleados'):
        sys_db.create_collection('empleados')
    
    if not sys_db.has_collection('departamentos'):
        sys_db.create_collection('departamentos')
        
    if not sys_db.has_collection('jerarquia'):
        sys_db.create_collection('jerarquia', edge=True)

init_db()

employees = sys_db.collection('empleados')
departments = sys_db.collection('departamentos')
hierarchy = sys_db.collection('jerarquia')

@app.route('/')
def home():
    return render_template('index.html')

# Los endpoints del CRUD
@app.route('/api/data', methods=['GET'])
def get_data():
    aql_emps = "FOR e IN empleados RETURN MERGE(e, { _key: e._key })"
    aql_depts = "FOR d IN departamentos RETURN MERGE(d, { _key: d._key })"
    aql_rels = """
    FOR h IN jerarquia 
    RETURN { 
        _key: h._key, 
        _from: PARSE_IDENTIFIER(h._from).key, 
        _to: PARSE_IDENTIFIER(h._to).key 
    }
    """
    
    emps = list(sys_db.aql.execute(aql_emps))
    depts = list(sys_db.aql.execute(aql_depts))
    rels = list(sys_db.aql.execute(aql_rels))
    
    return jsonify({
        'empleados': emps,
        'departamentos': depts,
        'jerarquia': rels
    })

@app.route('/api/empleados', methods=['POST'])
def create_employee():
    data = request.json
    meta = employees.insert(data)
    return jsonify({'_key': meta['_key']})

@app.route('/api/empleados/<key>', methods=['DELETE'])
def delete_employee(key):
    employees.delete(key)
    # Borrar relaciones huérfanas con AQL
    sys_db.aql.execute(
        "FOR h IN jerarquia FILTER h._from == @id OR h._to == @id REMOVE h IN jerarquia",
        bind_vars={'id': f'empleados/{key}'}
    )
    return jsonify({'success': True})

@app.route('/api/empleados/<key>', methods=['PUT'])
def update_employee(key):
    data = request.json
    employees.update({'_key': key}, data)
    return jsonify({'success': True, '_key': key})

@app.route('/api/departamentos', methods=['POST'])
def create_department():
    data = request.json
    meta = departments.insert(data)
    return jsonify({'_key': meta['_key']})

@app.route('/api/departamentos/<key>', methods=['DELETE'])
def delete_department(key):
    departments.delete(key)
    return jsonify({'success': True})

@app.route('/api/jerarquia', methods=['POST'])
def create_relationship():
    data = request.json
    # ArangoDB Edge requiere _from y _to con el nombre de la colección
    edge = {
        '_from': f"empleados/{data['managerId']}",
        '_to': f"empleados/{data['employeeId']}"
    }
    try:
        hierarchy.insert(edge)
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/api/jerarquia/eliminar', methods=['POST'])
def delete_relationship():
    data = request.json
    # Borrado preciso usando AQL
    query = """
    FOR h IN jerarquia
    FILTER h._from == @from_id AND h._to == @to_id
    REMOVE h IN jerarquia
    """
    sys_db.aql.execute(query, bind_vars={
        'from_id': f"empleados/{data['from']}",
        'to_id': f"empleados/{data['to']}"
    })
    return jsonify({'success': True})


@app.route('/api/avanzado/<action>/<key>', methods=['GET'])
def advanced_graph_query(action, key):
    start_node = f"empleados/{key}"
    
    # INBOUND = Buscar hacia arriba (Jefes)
    # OUTBOUND = Buscar hacia abajo (Subordinados)
    direction = 'INBOUND' if action == 'superiores' else 'OUTBOUND'
    
    # Busca desde 1 nivel hasta 10 niveles de profundidad
    query = f"""
    FOR v, e, p IN 1..10 {direction} @start_node jerarquia
    RETURN v
    """
    
    cursor = sys_db.aql.execute(query, bind_vars={'start_node': start_node})
    return jsonify(list(cursor))

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)