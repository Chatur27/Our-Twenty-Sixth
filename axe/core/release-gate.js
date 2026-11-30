// A green test job is not visual approval. Bind every sign-off to one exact candidate.
export const productionGates=['automatedRegression','referenceVisualReview','fullMotionReview','approvedAssets','targetDevicePerformance','commercialDeployment'];
const isSha=x=>typeof x==='string'&&/^[0-9a-f]{40}$/i.test(x);
export function evaluateRelease(manifest,{expectedCommit}={}){
 const candidate=manifest?.candidateCommit;const bound=isSha(candidate)&&isSha(expectedCommit)&&candidate===expectedCommit;
 const missing=productionGates.filter(k=>{const g=manifest?.gates?.[k];return !bound||g?.approved!==true||g.commit!==candidate||typeof g.evidence!=='string'||!g.evidence.trim()||typeof g.reviewedBy!=='string'||!g.reviewedBy.trim()||typeof g.reviewedAt!=='string'||!Number.isFinite(Date.parse(g.reviewedAt))});
 return {approved:manifest?.schema===2&&manifest.releaseApproved===true&&bound&&missing.length===0,missing,candidateBound:bound};
}
