// Explicit quality gate; green automated checks alone never approve a production release.
export const productionGates=['automatedRegression','referenceVisualReview','fullMotionReview','approvedAssets','targetDevicePerformance','commercialDeployment'];
export function evaluateRelease(manifest){const missing=productionGates.filter(k=>manifest?.gates?.[k]?.approved!==true||typeof manifest.gates[k].evidence!=='string'||!manifest.gates[k].evidence.trim());return {approved:manifest?.releaseApproved===true&&missing.length===0,missing}}
