"""Re-receive two frozen self compilations using the current native binary."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from regression import read_archive,bound_sources
from runtime import Trial, profile, sha
from language import canonical

p=argparse.ArgumentParser();p.add_argument('--binary',required=True);p.add_argument('--output',required=True)
a=p.parse_args();t=Trial(a.binary,a.output,preflight=True);bound_sources();files=read_archive('primary')
execution=json.loads((Path(__file__).resolve().parent/'evidence/attempt-2/execution.json').read_text())

def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()

def receive_pair(name):
    expected=json.loads(files[name+'.run.adva'])
    program=json.loads(files[name+'.program.adva']);data=json.loads(files[name+'.input.json'])
    assert expected['program']==program and expected['input']==data and expected['fuel']==200000
    historical=expected['profile'];current=profile();assert historical!=current
    checkpoint=t.save(name+'.checkpoint.adva',files[name+'.run.adva'])
    result=t.native(name+'-receiving',program,data,quantum=0,check=checkpoint,refuse=True)
    assert result is None
    call=t.calls[-1];stderr=(t.out/(name+'-receiving.stderr.txt')).read_text()
    assert call['exit_code']==2 and stderr.splitlines()[0]=='adva: checkpoint context mismatch'
    pair={
        'schema':'adva.profile-split-receiving-pair.v0',
        'status':'HistoricalWitnessRetained/LiveContextRefused',
        'name':name,
        'common_context':{
            'program_sha256':digest(program),
            'input_sha256':digest(data),
            'fuel':expected['fuel'],
            'checkpoint_sha256':sha(checkpoint),
        },
        'historical_witness':{
            'profile':historical,
            'state_sha256':digest(expected['state']),
            'spent':expected['state']['spent'],
            'frozen_binary_sha256':execution['binary_sha256'],
        },
        'live_refusal':{
            'profile':current,
            'binary_sha256':sha(t.binary),
            'exit_code':call['exit_code'],
            'reason':'checkpoint context mismatch',
            'output_created':False,
        },
        'claim_boundary':{
            'cross_profile_semantic_equivalence':False,
            'historical_checkpoint_accepted_by_live_authority':False,
            'new_execution_claimed':False,
        },
        'residual':'No native receiver for historical-profile checkpoints is constructed.',
    }
    t.save(name+'.profile-split-receiving-pair.json',pair)
    return pair

pairs=[receive_pair(name) for name in ('self-c1','self-c2')]
assert pairs[0]['historical_witness']['profile']==pairs[1]['historical_witness']['profile']
assert pairs[0]['live_refusal']['profile']==pairs[1]['live_refusal']['profile']
cost=t.finish('PassedProfileSplitReceivingPairs',{'pairs':len(pairs),'refused_checkpoints':len(pairs)})
print(json.dumps({'status':cost['status'],'pairs':len(pairs),'refused_checkpoints':len(pairs)}))
