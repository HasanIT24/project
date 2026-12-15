
from flask_wtf import FlaskForm
from wtforms import (
    StringField,
    PasswordField,
    SelectField,
    SelectMultipleField,
    SubmitField
)
from wtforms.validators import (
    DataRequired,
    Email,
    Length,
    Optional
)


class UserForm(FlaskForm):
    name = StringField(
        "Nama Pengguna",
        validators=[
            DataRequired(message="Nama wajib diisi."),
            Length(max=150)
        ]
    )

    email = StringField(
        "Email",
        validators=[
            DataRequired(message="Email wajib diisi."),
            Email(),
            Length(max=150)
        ]
    )

    password = PasswordField(
        "Password",
        validators=[
            Optional(),
            Length(min=8, message="Password minimal 8 karakter.")
        ]
    )

    tenant_id = SelectField(
        "Bisnis / Tenant",
        coerce=int,
        validators=[DataRequired()]
    )

    role = SelectField(
        "Role",
        choices=[
            ("store_admin", "Admin Toko"),
            ("cashier", "Kasir")
        ],
        validators=[DataRequired()]
    )

    store_ids = SelectMultipleField(
        "Cabang yang Dapat Diakses",
        coerce=int,
        validators=[
            DataRequired(message="Pilih minimal satu cabang.")
        ]
    )

    submit = SubmitField("Simpan Pengguna")


class UserEditForm(FlaskForm):
    name = StringField(
        "Nama Pengguna",
        validators=[
            DataRequired(),
            Length(max=150)
        ]
    )

    email = StringField(
        "Email",
        validators=[
            DataRequired(),
            Email(),
            Length(max=150)
        ]
    )

    role = SelectField(
        "Role",
        choices=[
            ("store_admin", "Admin Toko"),
            ("cashier", "Kasir")
        ],
        validators=[DataRequired()]
    )

    status = SelectField(
        "Status Keanggotaan",
        choices=[
            ("active", "Aktif"),
            ("inactive", "Nonaktif")
        ],
        validators=[DataRequired()]
    )

    store_ids = SelectMultipleField(
        "Cabang yang Dapat Diakses",
        coerce=int,
        validators=[
            DataRequired(message="Pilih minimal satu cabang.")
        ]
    )

    submit = SubmitField("Simpan Perubahan")
