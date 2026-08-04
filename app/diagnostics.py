from app.version import VERSION_INFO


def diagnostic_report(context) -> str:
    packer = context.scs_packer.detect()
    legacy = context.settings.legacy_projects()
    return "\n".join((
        f"Product: {VERSION_INFO.product_name}",
        f"Versie: {VERSION_INFO.release_version}",
        f"Build: {VERSION_INFO.build}",
        f"Projectroot: {context.project_root}",
        f"SCS Game Archive Packer: {packer or 'niet ingesteld'}",
        f"Legacyprojecten gevonden: {len(legacy)}",
    ))
