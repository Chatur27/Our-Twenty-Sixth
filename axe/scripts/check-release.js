import {readFileSync} from 'node:fs';import {evaluateRelease} from '../core/release-gate.js';
// The attestation must be detached: a tracked file cannot contain its own enclosing commit SHA.
const manifestPath=process.env.AXE_REVIEW_MANIFEST;
const m=JSON.parse(readFileSync(manifestPath||new URL('../release-status.json',import.meta.url),'utf8'));
const result=evaluateRelease(m,{expectedCommit:process.env.AXE_CANDIDATE_SHA});
if(!manifestPath){result.approved=false;result.reason='Detached exact-candidate review manifest required';}
console.log(JSON.stringify(result,null,2));if(!result.approved)process.exitCode=1;
