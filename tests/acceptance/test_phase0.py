from tests.conftest import ROOT

STEERING = ["CONSIGNE.md", "PLAN.md", "SOURCES.yaml", "ENTITIES.yaml", "DECISIONS.md",
            "GAPS.md", "JOURNAL.md", "V1_BACKLOG.md"]
ROLES = ["eclaireur-sources", "cartographe-osm", "chasseur-profondeurs", "lecteur-documents",
         "documentaliste", "topologue-voies", "modeleur-interieurs", "estimateur",
         "modelisateur", "developpeur-carte", "verificateur"]


def test_steering_files():
    for f in STEERING:
        assert (ROOT / f).is_file(), f


def test_roles_defined():
    for r in ROLES:
        assert (ROOT / ".claude" / "agents" / f"{r}.md").is_file(), r


def test_directory_tree():
    for d in ["data/interim", "data/canonical", "pipeline/adapters", "pipeline/inference",
              "pipeline/export", "pipeline/checks", "viewer", "tests/acceptance", "reports"]:
        assert (ROOT / d).is_dir(), d
