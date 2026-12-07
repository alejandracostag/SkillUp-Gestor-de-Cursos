from database import db


class Curso(db.Model):
    __tablename__ = "curso"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    nombre = db.Column(db.String(255), nullable=False)
    categoria = db.Column(db.String(120), nullable=False)
    nivel = db.Column(db.String(50), nullable=False)
    duracion = db.Column(db.Integer, nullable=False)
    precio = db.Column(db.Integer, nullable=False)
    certificado = db.Column(db.Boolean, default=False)
    filename = db.Column(db.String(120), nullable=True, unique=True)

    user_id = db.Column(db.String(36), db.ForeignKey("user.id"), nullable=False)
    user = db.relationship("User", back_populates="cursos")
    
    @property
    def imagen(self):
        return self.filename

    @imagen.setter
    def imagen(self, value):
        self.filename = value