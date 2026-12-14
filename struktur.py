
from pathlib import Path

# Nama folder utama proyek
PROJECT_NAME = "kasirpro"

# Struktur folder dan file
structure = {
    "app": {
        "__init__.py": None,
        "extensions.py": None,
        "config.py": None,

        "models": {
            "__init__.py": None,
            "user.py": None,
            "tenant.py": None,
            "store.py": None,
            "membership.py": None,
        },

        "modules": {
            "auth": {
                "__init__.py": None,
                "routes.py": None,
            },
            "superadmin": {
                "__init__.py": None,
                "routes.py": None,
            },
        },

        "templates": {
            "base.html": None,
            "auth": {
                "login.html": None,
            },
            "superadmin": {
                "dashboard.html": None,
            },
        },

        "static": {
            "css": {},
            "js": {},
            "img": {},
        },
    },

    "migrations": {},
    "instance": {},
    "tests": {},

    ".env": None,
    ".env.example": None,
    ".gitignore": None,
    "requirements.txt": None,
    "run.py": None,
}


def create_structure(base_path, items):
    for name, content in items.items():
        path = base_path / name

        if isinstance(content, dict):
            path.mkdir(parents=True, exist_ok=True)
            create_structure(path, content)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)

            if not path.exists():
                path.touch()
                print(f"[FILE] {path}")
            else:
                print(f"[SKIP] {path} sudah ada")


def main():
    project_path = Path(PROJECT_NAME)

    project_path.mkdir(parents=True, exist_ok=True)

    print("=" * 45)
    print("MEMBUAT STRUKTUR PROYEK KASIRPRO")
    print("=" * 45)

    create_structure(project_path, structure)

    print("\n" + "=" * 45)
    print("STRUKTUR KASIRPRO BERHASIL DIBUAT!")
    print(f"Lokasi: {project_path.resolve()}")
    print("=" * 45)


if __name__ == "__main__":
    main()
