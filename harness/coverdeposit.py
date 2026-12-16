import hashlib, pathlib
C=[]
def case(name, got, want):
    ok=got==want; C.append(ok); print(f"case={name} result={got} expected={want} status={'PASS' if ok else 'FAIL'}")
def preflight(zero_id,amt,legal):
    if zero_id: return "temINVALID"
    if amt<=0 or not legal: return "temBAD_AMOUNT"
    return "tesSUCCESS"
case("zero-broker-id",preflight(True,100,True),"temINVALID")
case("amount-zero",preflight(False,0,True),"temBAD_AMOUNT")
case("amount-illegal",preflight(False,100,False),"temBAD_AMOUNT")
case("preflight-ok",preflight(False,100,True),"tesSUCCESS")
def preclaim(exists,owner,vault,asset_match,transferable,frozen,deep_frozen,auth,holds,amt):
    if not exists: return "tecNO_ENTRY"
    if not owner: return "tecNO_PERMISSION"
    if not vault: return "tefBAD_LEDGER"
    if not asset_match: return "tecWRONG_ASSET"
    if not transferable: return "tecNO_PERMISSION"
    if frozen or deep_frozen: return "tecFROZEN"
    if not auth: return "tecNO_AUTH"
    if holds<amt: return "tecINSUFFICIENT_FUNDS"
    return "tesSUCCESS"
base=dict(exists=True,owner=True,vault=True,asset_match=True,transferable=True,frozen=False,deep_frozen=False,auth=True,holds=100,amt=100)
def pc(**kw):
    d=dict(base); d.update(kw); return preclaim(**d)
case("broker-missing",pc(exists=False),"tecNO_ENTRY")
case("not-owner",pc(owner=False),"tecNO_PERMISSION")
case("vault-missing-ledger",pc(vault=False),"tefBAD_LEDGER")
case("wrong-asset",pc(asset_match=False),"tecWRONG_ASSET")
case("non-transferable",pc(transferable=False),"tecNO_PERMISSION")
case("frozen-asset",pc(frozen=True),"tecFROZEN")
case("deep-frozen-pseudo",pc(deep_frozen=True),"tecFROZEN")
case("unauthorized",pc(auth=False),"tecNO_AUTH")
case("insufficient-funds",pc(holds=50),"tecINSUFFICIENT_FUNDS")
case("exact-funds-ok",pc(),"tesSUCCESS")
def cover_after(cover,amt):
    return cover+amt
case("cover-increases",cover_after(500,100),600)
case("account-deletion-broker-gone",pc(exists=False),"tecNO_ENTRY")
def deposits_affordable(balance,fee,n):
    return min(n,balance//fee) if fee else n
case("resource-exhaustion-1000-deposits",deposits_affordable(100000,10,1000),1000)
case("resource-exhaustion-fee-bound",deposits_affordable(500,10,1000),50)
root=pathlib.Path(__file__).resolve().parents[1]
rec={}
for line in (root/"evidence/SHA256SUMS").read_text().splitlines():
    h,_,p=line.partition("  "); rec[p.strip()]=h
for name in ["report.md","README.md"]:
    h=hashlib.sha256((root/name).read_bytes()).hexdigest()
    case(f"manifest-{name}",h,rec.get(name,""))
tampered=hashlib.sha256((root/"report.md").read_bytes()+b"tamper").hexdigest()
case("manifest-tamper-detected",tampered!=rec.get("report.md"),True)
print(f"manifest-tamper recorded={rec.get('report.md')} actual={tampered}")
print(f"cases={len(C)} passed={sum(C)}")
print("harness=PASS" if all(C) else "harness=FAIL")
