import React from 'react';
import { Claim } from '../data/claims';

type Props = { claim: Claim; onBack: () => void; onDecide: (status: string) => void };

// Screen 3: the same three buttons for every claim
export default function Decision({ claim, onBack, onDecide }: Props) {
  return (
    <>
      <button className="link" onClick={onBack}>Back to summary</button>
      <h1>Decision for {claim.claim_id}</h1>
      <div className="card">
        <p>Status: <strong>{claim.status}</strong></p>
        <button onClick={() => onDecide('Approved')}>Approve</button>
        <button className="quiet" onClick={() => onDecide('Rejected')}>Reject</button>
        <button className="quiet" onClick={() => onDecide('Sent back')}>Send back</button>
      </div>
    </>
  );
}
