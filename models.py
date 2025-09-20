from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Paciente(db.Model):
    __tablename__ = 'pacientes'  # Nome explícito da tabela

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    data_entrada = db.Column(db.DateTime, default=datetime.utcnow)
    prioridade = db.Column(db.String(20), nullable=False)
    status = db.Column(db.String(50), default="Na fila")
    data_estimada = db.Column(db.DateTime)

    def __repr__(self):
        return f'<Paciente {self.nome}>'
