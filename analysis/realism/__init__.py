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
        "fit.ROOT": None,
        "fit.shown": "path",
        "fit.code_version": "",
        "fit.OPERATING": None,
        "fit.workers": "jobs",
        "fit.usage": "jobs",
        "m5.Calendar": "dates events snap week weeks",
        "m5.Files": "folder simulated",
        "m5.Files.sales": "self items stores first_day last_day purpose",
        "m5.Files.prices": "self items stores first_day last_day purpose",
        "m5.STRATA": None,
        "m5.CALENDAR": None,
        "m5.SALES": None,
        "m5.PRICES": None,
        "m5.NOTE": None,
        "m5.split_stores": "states",
        "m5.windows": "T",
        "m5.choose_items": "items volume nonzero_share",
        "model.Spec": "zero_inflated harmonics events leads",
        "model.log_probability": "y eta log_k logit_pi",
        "model.shared_columns": "dates events snap spec",
        "rules.mean_listed": "sales listed",
        "rules.suspect_days": "sales listed mu_bar",
        "rules.reference_price": "cents",
        "rules.chargeable": "cents reference",
        "rules.source_of": "beta s band",
        "rules.band_of": "shelf_class bands",
        "rules.shelf_classes": "items",
        "recovery.last_commit": "path",
        "recovery.Truth": "note",
        "recovery.Truth.level": "self item store day cents",
        "recovery.Truth.effect": "self dept column",
        "simulate.generate": "name s folder",
    },
    # what an object holds, or an entry has
    "held by": {
        "fit.code_version": "tree rests_on stale_files",
        "fit.Sample": "items data.y data.q data.item inside",
        "fit.make_fit": "elasticity",
        "fit.elasticities": "beta s",
        "m5.Files": "calendar states reads",
        "m5.read": "purpose table stores first_day last_day",
        "recovery.Truth": "items item_stores values",
    },
    # the true values that a simulated set's note holds
    "truth": "effects.FOODS_1.weekday items.0.elasticity items.0.list_cents item_stores.0.k item_stores.0.zero_share stockouts.0.item stockouts.0.store stockouts.0.first_day stockouts.0.days",
    # the fields of T2.4's files; 0 stands for each entry of a list
    "files": {
        "result.json": "data_origin inputs.sha256 stores.train_dev selected.spec selected.score holdout_checks.days holdout_checks.residual_autocorrelation.7 "
                       "holdout_checks.residual_autocorrelation.28 dispersion_limits.holdout code.commit",
        "blobs/parameters.json": "classification_band parameters.0.id fitted.skus.0.item fitted.skus.0.dept fitted.skus.0.shelf_class fitted.skus.0.volume_group fitted.skus.0.source",
    },
}
