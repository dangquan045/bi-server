from typing import List, Union, Any, Dict


PACAKGES = [
    "lifetime_membership",
    "one_month_credit",
    "one_year_credit",
    "oxford_advanced",
    "oxford_all_books",
    "oxford_elementary",
    "oxford_intermediate",
    "oxford_pre_intermediate",
    "oxford_starter",
    "oxford_upper_intermediate",
    "six_months_credit",
    "three_months_credit",
    "two_years_credit",
    "K12_BOOK_1",
    "K12_BOOK_2",
    "K12_BOOK_3",
    "K12_BOOK_6",
    "K12_BOOK_7",
    "K12_BOOK_10",
    "one_month_credit_sa",
    "three_months_credit_sa",
    "one_year_credit_sa",
    "one_month_credit_premium",
    "three_months_credit_premium",
    "one_year_credit_premium",
    "ielts_band_6",
    "ielts_band_7",
    "ielts_band_9",
    "combo_ielts_band_6_7_9",
    "lifetime_membership_ai_role_play_sa"
]

AMOUNT_PACKAGES: List[Union[str, Any]] = [i + "_amount" for i in PACAKGES]

QUANTITY_PACKAGES: List[Union[str, Any]] = [i + "_quantity" for i in PACAKGES]

QUANTITY_PACKAGES_NAME: Dict = {
    "one_month_credit": "KHÓA HỌC NÓI TIẾNG ANH ELSA 1 THÁNG",
    "three_months_credit": "KHÓA HỌC NÓI TIẾNG ANH ELSA 3 THÁNG",
    "six_months_credit": "KHÓA HỌC NÓI TIẾNG ANH ELSA 6 THÁNG",
    "one_year_credit": "KHÓA HỌC NÓI TIẾNG ANH ELSA 1 NĂM",
    "two_years_credit": "KHÓA HỌC NÓI TIẾNG ANH ELSA 2 NĂM",
    "lifetime_membership": "KHÓA HỌC NÓI TIẾNG ANH ELSA KHÔNG GIỚI HẠN",
    "oxford_starter": "Book 1 - Oxford Starter",
    "oxford_elementary": "Book 2 - Oxford Elementary",
    "oxford_pre_intermediate": "Book 3 - Oxford Pre-Intermediate",
    "oxford_intermediate": "Book 4 - Oxford Intermediate",
    "oxford_upper_intermediate": "Book 5 - Oxford Upper-Intermediate",
    "oxford_advanced": "Book 6 - Oxford Advanced",
    "oxford_all_books": "Oxford All books",
    "oxford_momo_test": "oxford_momo_test",
    "elsa_momo_test": "elsa_momo_test",
    "K12_BOOK_1": "BOOK 1 - Tiếng Anh English Discovery 1",
    "K12_BOOK_2": "BOOK 2 - Tiếng Anh English Discovery 2",
    "K12_BOOK_3": "BOOK 3 - Tiếng Anh English Discovery 3",
    "K12_BOOK_6": "BOOK 6 - Tiếng Anh English Discovery 6",
    "K12_BOOK_7": "BOOK 7 - Tiếng Anh English Discovery 7",
    "K12_BOOK_10": "BOOK 10 - Tiếng Anh English Discovery 10",
    "one_year_credit_sa": "Speech Analyzer 1 năm",
    "three_months_credit_sa": "Speech Analyzer 3 tháng",
    "one_month_credit_sa": "Speech Analyzer 1 tháng",
    "one_year_credit_premium": "ELSA Premium 1 năm",
    "three_months_credit_premium": "ELSA Premium 3 tháng",
    "one_month_credit_premium": "ELSA Premium 1 tháng",
    "lifetime_membership_premium": "ELSA Premium trọn đời",
    "one_year_credit_nova_premium": "ELSA Premium 1 năm",
    "three_months_credit_nova_premium": "ELSA Premium 3 tháng",
    "one_month_credit_nova_premium": "ELSA Premium 1 tháng",
    "lifetime_membership_nova_premium": "ELSA Premium trọn đời",
    "ielts_band_6": "ielts_band_6",
    "ielts_band_7": "ielts_band_7",
    "ielts_band_9": "ielts_band_9",
    "combo_ielts_band_6_7_9": "combo_ielts_band_6_7_9",
    "lifetime_membership_ai_role_play_sa": "Conversation Bundle",
}

QUANTITY_PACKAGES_NAME_EN: Dict = {
    # ELSA Pro
    "one_month_credit": "ELSA Pro 1 Month",
    "three_months_credit": "ELSA Pro 3 Months",
    "six_months_credit": "ELSA Pro 6 Months",
    "one_year_credit": "ELSA Pro 1 Year",
    "two_years_credit": "ELSA Pro 2 Years",
    "lifetime_membership": "ELSA Pro Lifetime Membership",

    # Oxford book
    "oxford_starter": "Book 1 - Oxford Starter",
    "oxford_elementary": "Book 2 - Oxford Elementary",
    "oxford_pre_intermediate": "Book 3 - Oxford Pre-Intermediate",
    "oxford_intermediate": "Book 4 - Oxford Intermediate",
    "oxford_upper_intermediate": "Book 5 - Oxford Upper-Intermediate",
    "oxford_advanced": "Book 6 - Oxford Advanced",
    "oxford_all_books": "Oxford All books",
    
    #Happer collins
    "book_1_lifetime_toeic_hpc": "Collins Skills for the TOEIC® Test",
    "book_2_lifetime_toefl_hpc": "Skills For The TOEFL iBT TEST",
    "book_3_lifetime_ready_ielts_hpc": "Get ready for IELTS Speaking",
    "book_4_lifetime_speaking_ielts_hpc": "Speaking for IELTS",
    "hpc_all_books": "Combo 4 books Harper Collins",

    # IELTS Band
    "ielts_band_6": "BOOK - IELTS Band 6",
    "ielts_band_7": "BOOK - IELTS Band 7",
    "ielts_band_9": "BOOK - IELTS Band 9",
    "combo_ielts_band_6_7_9": "All Books IELTS Band",
    
    # Premium Package
    "one_month_credit_premium": "ELSA Premium 1 Months",
    "three_months_credit_premium": "ELSA Premium 3 Months",
    "six_months_credit_premium": "ELSA Premium 6 Months",
    "one_year_credit_premium": "ELSA Premium 1 Year",
    "lifetime_membership_premium": "ELSA Premium Lifetime",
    "one_month_credit_nova_premium": "ELSA Premium 1 Months",
    "three_months_credit_nova_premium": "ELSA Premium 3 Months",
    "six_months_credit_nova_premium": "ELSA Premium 6 Months",
    "one_year_credit_nova_premium": "ELSA Premium 1 Year",
    "lifetime_membership_nova_premium": "ELSA Premium Lifetime",
}

QUANTITY_PACKAGES_NAME_TH: Dict = {
    # ELSA Pro
    "one_month_credit": "แพ็คเกจ ELSA Pro 1 เดือน",
    "three_months_credit": "แพ็คเกจ ELSA Pro 3 เดือน",
    "six_months_credit": "แพ็คเกจ ELSA Pro 6 เดือน",
    "one_year_credit": "แพ็คเกจ ELSA Pro 1 ปี",
    "two_years_credit": "แพ็คเกจ ELSA Pro 2 ปี",
    "lifetime_membership": "แพ็คเกจ ELSA Pro ตลอดชีพ",

    # Oxford book
    "oxford_starter": "แพ็คเกจ Oxford Starter",
    "oxford_elementary": "แพ็คเกจ Oxford Elementary",
    "oxford_pre_intermediate": "แพ็คเกจ Oxford Pre Intermediate",
    "oxford_intermediate": "แพ็คเกจ Oxford Intermediate",
    "oxford_upper_intermediate": "แพ็คเกจ Oxford Upper-Intermediate",
    "oxford_advanced": "แพ็คเกจ Oxford Advanced",
    "oxford_all_books": "แพ็คเกจ OXFORD All Books",
    
    # FOR SA
    "one_month_credit_sa": "แพ็คเกจ Speech Analyzer 1 เดือน",
    "three_months_credit_sa": "แพ็คเกจ Speech Analyzer 3 เดือน",
    "six_months_credit_sa": "แพ็คเกจ Speech Analyzer 6 เดือน",
    "one_year_credit_sa": "แพ็คเกจ Speech Analyzer 1 ปี",
    "two_years_credit_sa": "แพ็คเกจ Speech Analyzer 2 ปี",
    "lifetime_membership_sa": "แพ็คเกจ Speech Analyzer ตลอดชีพ",
    
    #Happer collins
    "book_1_lifetime_toeic_hpc": "แพ็คเกจ Collins Skills for the TOEIC® Test",
    "book_2_lifetime_toefl_hpc": "แพ็คเกจ Skills For The TOEFL iBT Test",
    "book_3_lifetime_ready_ielts_hpc": "แพ็คเกจ Get ready for IELTS Speaking",
    "book_4_lifetime_speaking_ielts_hpc": "แพ็คเกจ Speaking for IELTS",
    "hpc_all_books": "คอมโบ หนังสือ Harper Collins 4 เล่ม",

    # IELTS Band
    "ielts_band_6": "แพ็คเกจ IELTS Band 6",
    "ielts_band_7": "แพ็คเกจ IELTS Band 7",
    "ielts_band_9": "แพ็คเกจ IELTS Band 9",
    "combo_ielts_band_6_7_9": "คอมโบ IELTS Band",

    # Premium Package
    "one_month_credit_premium": "ELSA Premium 1 เดือน",
    "three_months_credit_premium": "ELSA Premium 3 เดือน",
    "six_months_credit_premium": "ELSA Premium 6 เดือน",
    "one_year_credit_premium": "ELSA Premium 1 ปี",
    "lifetime_membership_premium": "ELSA Premium ตลอดชีพ",
    "one_month_credit_nova_premium": "ELSA Premium 1 เดือน",
    "three_months_credit_nova_premium": "ELSA Premium 3 เดือน",
    "six_months_credit_nova_premium": "ELSA Premium 6 เดือน",
    "one_year_credit_nova_premium": "ELSA Premium 1 ปี",
    "lifetime_membership_nova_premium": "ELSA Premium ตลอดชีพ",
}

QUANTITY_PACKAGES_NAME_ID: Dict = {
    # ELSA Pro
    "one_month_credit": "Paket ELSA Pro 1 bulan",
    "three_months_credit": "Paket ELSA Pro 3 bulan",
    "six_months_credit": "Paket ELSA Pro 6 bulan",
    "one_year_credit": "Paket ELSA Pro 1 tahun",
    "two_years_credit": "Paket ELSA Pro 2 tahun",
    "lifetime_membership": "Paket ELSA Pro Selamanya",

    # Oxford book
    "oxford_starter": "Buku Oxford Business -  Buku 1 - Starter",
    "oxford_elementary": "Buku Oxford Business -  Buku 2 - Elementary",
    "oxford_pre_intermediate": "Buku Oxford Business -  Buku 3 - Pre-intermediate",
    "oxford_intermediate": "Buku Oxford Business -  Buku 4 - Intermediate",
    "oxford_upper_intermediate": "Buku Oxford Business -  Buku 5 - Upper Intermediate",
    "oxford_advanced": "Buku Oxford Business -  Buku 6 - Advanced",
    "oxford_all_books": "Kumpulan buku Oxford Business (6 buku)",
    
    # FOR SA
    "one_month_credit_sa": "Paket Speech Analyzer 1 bulan",
    "three_months_credit_sa": "Paket Speech Analyzer 3 bulan",
    "six_months_credit_sa": "Paket Speech Analyzer 6 bulan",
    "one_year_credit_sa": "Paket Speech Analyzer 1 tahun",
    "two_years_credit_sa": "Paket Speech Analyzer 2 tahun",
    "lifetime_membership_sa": "Paket Speech Analyzer Selamanya",
    
    #Happer collins
    "book_1_lifetime_toeic_hpc": "Buku Harper Collins Skills for the TOEIC® Test",
    "book_2_lifetime_toefl_hpc": "Buku Harper Collins Skills For The TOEFL iBT TEST",
    "book_3_lifetime_ready_ielts_hpc": "Buku Harper Collins Get ready for IELTS Speaking",
    "book_4_lifetime_speaking_ielts_hpc": "Buku Harper Collins Speaking for IELTS",
    "hpc_all_books": "Kumpulan buku Harper Collins (4 buku)",

    # IELTS Band
    "ielts_band_6": "Paket IELTS band 6",
    "ielts_band_7": "Paket IELTS Band 7",
    "ielts_band_9": "Paket IELTS Band 9",
    "combo_ielts_band_6_7_9": "Combo 3 paket IELTS band 6-7-9",

    # Premium Package
    "one_month_credit_premium": "ELSA Premium 1 bulan",
    "three_months_credit_premium": "ELSA Premium 3 bulan",
    "six_months_credit_premium": "ELSA Premium 6 bulan",
    "one_year_credit_premium": "ELSA Premium 1 tahun",
    "lifetime_membership_premium": "ELSA Premium Selamanya",
    "one_month_credit_nova_premium": "ELSA Premium 1 bulan",
    "three_months_credit_nova_premium": "ELSA Premium 3 bulan",
    "six_months_credit_nova_premium": "ELSA Premium 6 bulan",
    "one_year_credit_nova_premium": "ELSA Premium 1 tahun",
    "lifetime_membership_nova_premium": "ELSA Premium Selamanya",
}

QUANTITY_PACKAGES_LIST: Dict = {
    "lifetime_membership": "lifetime_membership",
    "one_month_credit": "one_month_credit",
    "one_year_credit": "one_year_credit",
    "oxford_advanced": "oxford_advanced",
    "oxford_all_books": "oxford_all_books",
    "oxford_elementary": "oxford_elementary",
    "oxford_intermediate": "oxford_intermediate",
    "oxford_pre_intermediate": "oxford_pre_intermediate",
    "oxford_starter": "oxford_starter",
    "oxford_upper_intermediate": "oxford_upper_intermediate",
    "six_months_credit": "six_months_credit",
    "three_months_credit": "three_months_credit",
    "two_years_credit": "two_years_credit",
    "K12_BOOK_1": "K12_BOOK_1",
    "K12_BOOK_2": "K12_BOOK_2",
    "K12_BOOK_3": "K12_BOOK_3",
    "K12_BOOK_6": "K12_BOOK_6",
    "K12_BOOK_7": "K12_BOOK_7",
    "K12_BOOK_10": "K12_BOOK_10",
    "one_month_credit_sa": "one_month_credit_sa",
    "three_months_credit_sa": "three_months_credit_sa",
    "one_year_credit_sa": "one_year_credit_sa",
    "one_month_credit_premium": "one_month_credit_premium",
    "three_months_credit_premium": "three_months_credit_premium",
    "one_year_credit_premium": "one_year_credit_premium",
    "one_month_credit_nova_premium": "one_month_credit_nova_premium",
    "three_months_credit_nova_premium": "three_months_credit_nova_premium",
    "one_year_credit_nova_premium": "one_year_credit_nova_premium",
    "ielts_band_6": "ielts_band_6",
    "ielts_band_7": "ielts_band_7",
    "ielts_band_9": "ielts_band_9",
    "combo_ielts_band_6_7_9": "combo_ielts_band_6_7_9",
    "lifetime_membership_ai_role_play_sa": "Conversation Bundle",
}

QUANTITY_PACKAGESOLD_NAME: Dict = {
    'book 1 - oxford starter': 'oxford_starter',
    'oxford starter': 'oxford_starter',
    'book 2 - oxford elementary': 'oxford_elementary',
    'oxford elementary': 'oxford_elementary',
    'book 3 - oxford pre-intermediate': 'oxford_pre_intermediate',
    'oxford pre-intermediate': 'oxford_pre_intermediate',
    'book 4 - oxford intermediate': 'oxford_intermediate',
    'oxford intermediate': 'oxford_intermediate',
    'book 5 - oxford upper-intermediate': 'oxford_upper_intermediate',
    'oxford upper-intermediate': 'oxford_upper_intermediate',
    'book 6 - oxford advanced': 'oxford_advanced',
    'oxford advanced': 'oxford_advanced',
    'oxford all books': 'oxford_all_books',
    'khóa học nói tiếng anh elsa 1 năm': 'one_year_credit',
    'khóa học nói tiếng anh elsa 1 tháng': 'one_month_credit',
    'khóa học nói tiếng anh elsa 2 năm': 'two_years_credit',
    'khóa học nói tiếng anh elsa 3 tháng': 'three_months_credit',
    'khóa học nói tiếng anh elsa 6 tháng': 'six_months_credit',
    'khóa học nói tiếng anh elsa không giới hạn': 'lifetime_membership',
    'oxford_all_books': 'oxford_all_books',
    'lifetime_membership': 'lifetime_membership',
    'one_month_credit': 'one_month_credit',
    'one_year_credit': 'one_year_credit',
    'oxford_advanced': 'oxford_advanced',
    'oxford_elementary': 'oxford_elementary',
    'oxford_intermediate': 'oxford_intermediate',
    'oxford_pre_intermediate': 'oxford_pre_intermediate',
    'oxford_starter': 'oxford_starter',
    'oxford_upper_intermediate': 'oxford_upper_intermediate',
    'six_months_credit': 'six_months_credit',
    'three_months_credit': 'three_months_credit',
    'two_years_credit': 'two_years_credit',
    'one_month_credit_sa': 'one_month_credit_sa',
    'three_months_credit_sa': 'three_months_credit_sa',
    'one_year_credit_sa': 'one_year_credit_sa',
    'one_month_credit_premium': 'one_month_credit_premium',
    'three_months_credit_premium': 'three_months_credit_premium',
    'one_year_credit_premium': 'one_year_credit_premium',
    'one_month_credit_nova_premium': 'one_month_credit_nova_premium',
    'three_months_credit_nova_premium': 'three_months_credit_nova_premium',
    'one_year_credit_nova_premium': 'one_year_credit_nova_premium',
    "ielts_band_6": "ielts_band_6",
    "ielts_band_7": "ielts_band_7",
    "ielts_band_9": "ielts_band_9",
    "combo_ielts_band_6_7_9": "combo_ielts_band_6_7_9",
    "lifetime_membership_ai_role_play_sa": "lifetime_membership_ai_role_play_sa",
}


V1_PACKAGE = [
    'lifetime_membership',
    'one_year_credit',
    'three_months_credit',
    'six_months_credit',
    'one_month_credit',
    'group_membership',
    'two_years_credit'
]

V1_TELCO = [
    'MOBI',
    'VIETTEL',
    'VNM',
    'VINA',
    'N/A',
    'GM'
]

V1_PHONE_TYPE = [
    'N/A',
    'Android',
    'iPhone',
    'PC',
    'MacBook'
]

V1_OS_VERSION = [
    'N/A',
    'Android 8',
    'Android 9',
    'OS 12_4',
    'Windows NT 10',
    'Android 10',
    'OS 14_2',
    'OS 14_3',
    'Windows NT 6.',
    'OS 13_3',
    'Android 5',
    'OS 13_7',
    'Android 7',
    'OS 14_0',
    'Android 1',
    'OS 11_4',
    'OS 13_5',
    'Android 6',
    'OS 10_3',
    'OS 13_6',
    'Android 4',
    'OS 12_5',
    'OS 13_1',
    'OS 14_1',
    'OS 11_2',
    'OS 11_0',
    'OS 12_3',
    'OS 14_4',
    'OS 13_2',
    'OS 12_1',
    'OS 12_0',
    'OS 12_2',
    'OS 9_2 ',
    'OS 13_4',
    'OS 11_3',
    'OS 9_2_',
    'OS 10_2',
    'Windows NT 5.',
    'OS 14_5',
    'OS 10_1',
    'OS 7_1']

V1_1_OS_VERSION = ['N/A',
                   'Windows NT 10',
                   'OS 14',
                   'Android 10',
                   'Android 9',
                   'Windows NT 6.',
                   'Android 8',
                   'Android 1',
                   'OS 13',
                   'OS 12',
                   'Android 7',
                   'Android 5',
                   'Android 6',
                   'OS 11',
                   'Android 4',
                   'OS 10',
                   'OS 15',
                   'Android 11',
                   'Android 12']


V1_BROWSER_TYPE = [
    'N/A',
    'Chrome',
    'Safari',
    'Firefox',
    'Opera'
]
