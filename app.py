from flask import Flask, render_template, request, jsonify
from models import db, Paciente
from datetime import datetime
import pandas as pd
import plotly.express as px
from datetime import datetime, timedelta

app = Flask(__name__)
app.config.from_object('config.Config')
db.init_app(app)

with app.app_context():
    db.create_all()


    Paciente.query.delete()

    pacientes = [
        Paciente(nome="João Silva", prioridade="Alta", data_entrada=datetime.utcnow() - timedelta(days=3)),
        Paciente(nome="Maria Oliveira", prioridade="Média", data_entrada=datetime.utcnow() - timedelta(days=5)),
        Paciente(nome="Carlos Souza", prioridade="Baixa", data_entrada=datetime.utcnow() - timedelta(days=2)),
        Paciente(nome="Ana Lima", prioridade="Alta", data_entrada=datetime.utcnow() - timedelta(days=1)),
        Paciente(nome="Lucas Mendes", prioridade="Média", data_entrada=datetime.utcnow() - timedelta(days=4)),
    ]

    db.session.bulk_save_objects(pacientes)
    db.session.commit()

    print("Pacientes adicionados com sucesso.")

@app.route('/')
def index():
    pacientes = Paciente.query.all()
    return render_template('index.html', pacientes=pacientes)

@app.route('/relatorio')
def relatorio():
    pacientes = Paciente.query.all()
    data = [{
        "nome": p.nome,
        "data_entrada": p.data_entrada,
        "prioridade": p.prioridade,
        "status": p.status,
        "dias_espera": (datetime.utcnow() - p.data_entrada).days
    } for p in pacientes]

    df = pd.DataFrame(data)

    # Gráfico de tempo de espera por paciente
    fig = px.bar(df, x='nome', y='dias_espera', color='prioridade', title="Tempo de Espera por Paciente")
    graph_html = fig.to_html(full_html=False)

    return render_template('relatorio.html', graph_html=graph_html)

@app.route('/reorganizar_fila', methods=['POST'])
def reorganizar_fila():
    pacientes = Paciente.query.all()

    # Reorganização simples: prioridade e tempo de espera
    prioridade_peso = {'alta': 0, 'média': 1, 'baixa': 2}
    pacientes_ordenados = sorted(
        pacientes,
        key=lambda x: (
            prioridade_peso.get(x.prioridade.lower(), 3),
            -(datetime.utcnow() - x.data_entrada).days
        )
    )

    for index, paciente in enumerate(pacientes_ordenados):
        paciente.status = f'Posição {index + 1}'
        db.session.commit()

    return jsonify({"message": "Fila reorganizada com sucesso!"})

if __name__ == "__main__":
    app.run(debug=True)
