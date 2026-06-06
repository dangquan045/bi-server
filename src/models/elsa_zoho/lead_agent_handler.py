import re


def get_phone_type(user_agent: str):
    if 'Android' in user_agent:
        return 'Android'
    elif 'iPhone' in user_agent:
        return 'iPhone'
    elif 'Windows' in user_agent:
        return 'PC'
    elif 'Macintosh' in user_agent:
        return 'MacBook'
    else:
        return 'N/A'


def get_os_version(device_type: str, user_agent: str):
    if device_type == 'iPhone':
        v = re.findall("\s*CPU iPhone OS \s*(\S+)\s*", user_agent)
        if len(v) == 0:
            return 'N/A'
        else:
            v = v[0]
            return "OS " + v[:2]
    elif device_type == 'Android':
        v = re.findall("\s*Android\s*(\S+)", user_agent)
        if len(v) == 0:
            return 'N/A'
        else:
            v = v[0]
            if len(v) == 3:
                return 'Android ' + v[:2]
            else:
                return 'Android ' + v[:1]
    elif device_type == 'PC':
        return user_agent[13:26]
    else:
        return 'N/A'


def get_browser_type(phone_type: str, user_agent: str):
    if phone_type == "iPhone":
        if "Safari" in user_agent:
            return "Safari"
        else:
            return "N/A"
    elif phone_type == "Android":
        if "Firefox" in user_agent:
            return "Firefox"
        elif "Opera" in user_agent:
            return "Opera"
        elif "Chrome" in user_agent:
            return "Chrome"
    else:
        return "N/A"

