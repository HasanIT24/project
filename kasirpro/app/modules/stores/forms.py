
from flask_wtf import FlaskForm
from wtforms import (
    StringField,
    TextAreaField,
    SelectField,
    SubmitField
)
from wtforms.validators import (
    DataRequired,
    Length,
    Optional,
    NumberRange
)


class StoreForm(FlaskForm):
    tenant_id = SelectField(
        "Bisnis / Tenant",
        coerce=int,
        validators=[
            DataRequired(message="Tenant wajib dipilih."),
            NumberRange(min=1, message="Pilih tenant yang valid.")
        ]
    )

    store_name = StringField(
        "Nama Toko / Cabang",
        validators=[
            DataRequired(message="Nama cabang wajib diisi."),
            Length(max=150)
        ]
    )

    phone = StringField(
        "Nomor Telepon",
        validators=[Optional(), Length(max=30)]
    )

    address = TextAreaField(
        "Alamat Cabang",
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

    submit = SubmitField("Simpan Cabang")


class StoreEditForm(FlaskForm):
    store_name = StringField(
        "Nama Toko / Cabang",
        validators=[
            DataRequired(message="Nama cabang wajib diisi."),
            Length(max=150)
        ]
    )

    phone = StringField(
        "Nomor Telepon",
        validators=[Optional(), Length(max=30)]
    )

    address = TextAreaField(
        "Alamat Cabang",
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

    submit = SubmitField("Simpan Perubahan")
