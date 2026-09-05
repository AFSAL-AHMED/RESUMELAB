import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pep_certificate.cert_builder import build_certificate

text = "Demonstrated active and enthusiastic participation throughout all programme sessions. Showed remarkable curiosity and commitment while exploring AI and ML concepts"
p = build_certificate(
    {'name': 'Afsal Ahmed', 'reg_no': 'CS2022001',
     'dept': 'Computer Science Engineering', 'cert_type': 'Excellence'},
    'AIML-PEP-2026-CSE-A4F8B2', text
)
print("Done:", p.name)
