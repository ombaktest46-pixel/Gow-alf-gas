"""Injected into the pinned launch_env before selecting any optional AA patch."""
def msaa_plan(identity, requested):
    approved = {
        ("01.00", "4e399baa5362f47be0066aaed208d7352f1fb43e590b74be3a639a392120f396"),
        ("01.02", "6e72330e9092e5164049b865e5568f2d450904001a73fe0a2f4b39194c195b3c"),
    }
    verified = identity.get('title_id') == 'CUSA01715' and (
        identity.get('app_version'), identity.get('eboot_sha256')) in approved
    mode = '2' if verified else '0'  # EXP5 ignores legacy selector values
    return {'ALF_MSAA':mode, 'ALF_MSAA_VERIFIED':str(int(verified))}, str(int(verified and mode != '0'))
