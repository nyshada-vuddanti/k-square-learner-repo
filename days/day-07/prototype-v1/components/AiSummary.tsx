import React from 'react';
import { Claim, rupees } from '../data/claims';

type Props = { claim: Claim; onBack: () => void; onNext: () => void };

// Screen 2: what the AI says about one claim
export default function AiSummary({ claim, onBack, onNext }: Props) {
  return (
    <>
      <button className="link" onClick={onBack}>Back to inbox</button>
      <h1>{claim.claim_id}: {claim.customer}</h1>
      <div className="card">
        <p>{claim.ai_answer.one_line_summary}</p>
        <p>Amount: <strong>{rupees(claim.ai_answer.amount_claimed_inr)}</strong></p>
      </div>
      <button onClick={onNext}>Go to decision</button>
    </>
  );
}
