"""Setting adopted by D-024: the command line counts the soft terms once per profile."""
from pipeline.inference import altitudes as A


def test_multiplicity_kept_by_default_on_command_line():
    assert A.MULTIPLICITY is True
    assert A.settings([])["multiplicity"] is True
    assert A.settings(["--multiplicity"])["multiplicity"] is True


def test_no_multiplicity_restores_the_old_setting():
    assert A.options(["--no-multiplicity"])["multiplicity"] is False
    assert A.settings(["--no-multiplicity"])["multiplicity"] is False


def test_settings_keep_the_other_options():
    r = A.settings(["--no-validation", "--curvature", "0.012"])
    assert r["validation"] is False and r["s_curvature"] == 0.012 and r["multiplicity"] is True
