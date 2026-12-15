
from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, SubmitField
from wtforms.validators import DataRequired, Length, Optional


class TenantForm(FlaskForm):
    business_name = StringField(
        "Nama Bisnis",
        validators=[
            DataRequired(message="Nama bisnis wajib diisi."),
            Length(max=150)
        ]
    )

    phone = StringField(
        "Nomor Telepon",
        validators=[Optional(), Length(max=30)]
    )

    address = TextAreaField(
        "Alamat Bisnis",
        validators=[Optional()]
    )

    status = SelectField(
        "Status",
        choices=[
            ("active", "Aktif"),
            ("inactive", "Nonaktif")
        ],
        validators=[DataRequired()]
    )

    submit = SubmitField("Simpan Tenant")
