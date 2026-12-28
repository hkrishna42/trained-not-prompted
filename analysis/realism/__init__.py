"""T2.10's realism report: where simulated demand is unlike the recorded sales. Its definitions are
docs/review_responses/T2.10a-definitions.md.

RELIES_ON is everything of T2.4's code (analysis/calibration), of its run's files and of the world generator's index that this
folder uses. After a merge, analysis/tests/test_realism_sides.py goes through it and names what has moved.
"""
RELIES_ON = {
    # function or class: its arguments, None for a constant
    "code": {
        "fit.Panel": "items depts stores states y cents reference",
        "fit.Sample": "panel cal dept spec last",
        "fit.Sample.mask": "self keep_suspect",
        "fit.Sample.holdout": "self",
        "fit.make_fit": "s mask what how",
        "fit.predict": "s f",
        "fit.elasticities": "f",
        "fit.sha256": "path",
        "fit.K_MIN": None,
        "fit.K_MAX": None,
        "m5.Calendar": "dates events snap week weeks",
        "m5.Files": "folder simulated",
        "m5.Files.sales": "self items stores first_day last_day purpose",
        "m5.Files.prices": "self items stores first_day last_day purpose",
        "m5.STRATA": None,
        "model.Spec": "zero_inflated harmonics events leads",
        "model.log_probability": "y eta log_k logit_pi",
        "rules.mean_listed": "sales listed",
        "rules.suspect_days": "sales listed mu_bar",
        "rules.reference_price": "cents",
        "rules.chargeable": "cents reference",
        "rules.source_of": "beta s band",
    },
    # what an object holds, or an entry has
    "held by": {
        "fit.Sample": "items data.y data.q data.item inside",
        "fit.make_fit": "elasticity",
        "fit.elasticities": "beta s",
        "m5.Files": "calendar states reads",
        "m5.read": "purpose table stores first_day last_day",
    },
    # the fields of T2.4's files; 0 stands for each entry of a list
    "files": {"result.json": "", "blobs/parameters.json": ""},
}
