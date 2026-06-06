

def convert_phone_number(lead_phone: str):
    """
    VIETTEL: 086, 096, 097, 098 | 016 ==> 03 | 032, 033, 034, 035, 036, 037, 038, 039
    VINAPHONE: 088, 091, 094 | 0123 > 083, 0124 > 084, 0125 > 085, 0127 > 081, 0129 > 082
    MOBIPHONE: 089, 090, 093 | 0120 > 070, 0121 > 079, 0122 > 077, 0126 > 076, 0128 > 078
    VIETNAMMOBILE: 092, 056, 058
    GMOBILE: 099, 059
    """
    lead_phone = lead_phone.replace(" ", "")
    lead_phone = lead_phone.replace(".", "")
    if len(lead_phone) == 10:
        P = lead_phone
        return P
    elif len(lead_phone) == 9:
        P = '0' + lead_phone
        return P
    else:
        if lead_phone.startswith('84'):
            if lead_phone[2:3] == '0':
                P = lead_phone[2:]
                return P
            else:
                P = '0' + lead_phone[2:]
                return P
        elif lead_phone.startswith('084'):
            P = '0' + lead_phone[3:]
            return P
        elif lead_phone.startswith('+84'):
            if lead_phone[3:4] == '0':
                P = lead_phone[3:]
                return P
            else:
                P = '0' + lead_phone[3:]
                return P
        elif lead_phone.startswith('(+84)'):
            P = '0' + lead_phone[5:]
            return P
        else:
            P = 'INVALID'
            return P


def telco_company(phone: str):
    VIETTEL = ['086', '096', '097', '098', '032', '033', '034', '035', '036', '037', '038', '039']
    VINA = ['088', '091', '094', '083', '084', '085', '081', '082']
    MOBI = ['089', '090', '093', '070', '079', '077', '076', '078']
    VNM = ['092', '056', '058']
    GM = ['099', '059']

    if phone == 'INVALID':
        return 'N/A'

    elif phone[:3] in VIETTEL:
        return 'VIETTEL'

    elif phone[:3] in VINA:
        return 'VINA'

    elif phone[:3] in MOBI:
        return 'MOBI'

    elif phone[:3] in VNM:
        return 'VNM'

    elif phone[:3] in GM:
        return 'GM'
    else:
        return 'N/A'
