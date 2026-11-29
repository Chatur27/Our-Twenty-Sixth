import {test} from 'node:test';import assert from 'node:assert/strict';import {samplePose,bottleClearance} from '../core/choreography.js';
test('closed shell fully conceals perfume',()=>{for(let i=0;i<=57;i++)assert.equal(samplePose(i/580).visible,false);assert.ok(bottleClearance(samplePose(0))>0)});
test('visible bottle clears both shell surfaces throughout 581 sampled poses',()=>{let min=Infinity;for(let i=0;i<=580;i++){const p=samplePose(i/580);if(p.visible)min=Math.min(min,bottleClearance(p))}assert.ok(min>.025,`minimum sampled clearance ${min}`)});
test('forward exit finishes before descent crosses surface',()=>{for(let i=0;i<=580;i++){const p=samplePose(i/580);if(p.bottle[1]<p.waterLevel){assert.ok(p.bottle[2]>=1.65-1e-8);assert.equal(p.lid,1.75)}}});
test('scrub and replay are deterministic',()=>{const t=.762;const a=samplePose(t);samplePose(1);samplePose(0);assert.deepEqual(samplePose(t),a)});
