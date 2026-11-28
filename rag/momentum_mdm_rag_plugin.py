# Momentum AI — MDM to RAG plug-in for Anjuna's notebook
# Paste as a new cell AFTER Stage 10A (RAG) and Stage 11 have run.
# Loads Meera's MDM from GitHub Pages; falls back to a local mdm_export.json.
import json, re, urllib.request

MDM_URL = 'https://<github-username>.github.io/momentum-mdm/mdm_export.json'   # Meera: put the real link here
def load_mdm(url=MDM_URL, local='mdm_export.json'):
    try:
        with urllib.request.urlopen(url, timeout=15) as r:
            print('MDM loaded from', url)
            return json.loads(r.read().decode('utf-8'))
    except Exception as exc:
        print('Could not reach', url, f'({type(exc).__name__}); using local file', local)
        with open(local, encoding='utf-8') as f:
            return json.load(f)
MDM = load_mdm()
CUSTOMERS_MDM = {c['id']: c for c in MDM['customers']}

# 1. Anjuna's retriever now searches the RM Live Guide notes N1-N7 (replaces K0-K6)
KB = [{'id': n['id'], 'text': n['title'] + '. ' + n['text']} for n in MDM['knowledge_notes']]
RETRIEVER = KnowledgeRetriever(KB)

# 2. Policy scope from the MDM: split facts by the customer's CURRENT consent
def permitted_facts(customer_id, consent=None):
    consent = consent or CUSTOMERS_MDM[customer_id]['consent']
    permitted, withheld = {}, {}
    for f in MDM['facts']:
        if f['customer'] != customer_id:
            continue
        gate = f['consent_needed']
        vulnerable = any(x in CUSTOMERS_MDM[customer_id]['flags'] for x in ('in_arrears', 'needs_extra_support'))
        if gate and not consent.get(gate, False):
            withheld[f['fact_id']] = f'needs consent: {gate}'
        elif vulnerable and f['topic'] in MDM.get('promotional_topics', []):
            withheld[f['fact_id']] = 'blocked by vulnerability flag'
        else:
            permitted[f['fact_id']] = f['text']
    return permitted, withheld

# 3. Evidence for one conversation turn = permitted facts + retrieved notes
#    The search query combines what the customer said with the topics of the
#    permitted facts and the consent situation, so retrieval follows the policy.
def turn_evidence(customer_id, customer_said, consent=None, k=3):
    permitted, withheld = permitted_facts(customer_id, consent)
    topics = {f['topic'] for f in MDM['facts'] if f['fact_id'] in permitted}
    flags = CUSTOMERS_MDM[customer_id]['flags']
    query = customer_said + ' ' + ' '.join(sorted(topics))
    if withheld:
        query += ' consent withdrawn offers marketing'
    if flags != 'none':
        query += ' arrears extra support difficulty'
    notes = [n for n in retrieve_knowledge(query, k=k) if n['similarity'] > 0]
    notes.append({'id': 'N7', 'text': next(x['text'] for x in KB if x['id'] == 'N7'), 'similarity': None})  # evidence protocol, always included
    evidence = dict(permitted)
    evidence.update({n['id']: n['text'] for n in notes})
    return evidence, withheld, [(n['id'], n['similarity']) for n in notes]

# 4. Citation check that accepts MDM IDs (PN-1, DO-3) and note IDs (N4)
CITE = re.compile(r'\[([A-Z]{1,3}-?\d+)\]')
def check_mdm_citations(text, evidence, withheld):
    cited = CITE.findall(text)
    if not cited:
        return False, 'no citations'
    leaked = [c for c in cited if c in withheld]
    if leaked:
        return False, f'cited withheld facts: {leaked}'
    unknown = [c for c in cited if c not in evidence]
    if unknown:
        return False, f'cited IDs not in evidence: {unknown}'
    return True, 'ok'

print('MDM loaded:', len(MDM['facts']), 'facts,', len(KB), 'knowledge notes | retriever:', RETRIEVER.mode)
