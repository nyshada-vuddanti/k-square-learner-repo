import React from 'react';
import { Claim, rupees } from '../data/claims';

type Props = { claims: Claim[]; onOpen: (id: string) => void };

// Screen 1: every claim, in the order of the data file
export default function ClaimsInbox({ claims, onOpen }: Props) {
  return (
    <>
      <h1>Claims inbox</h1>
      <table>
        <thead>
          <tr><th>Claim</th><th>Customer</th><th>Type</th><th className="num">Amount</th></tr>
        </thead>
        <tbody>
          {claims.map((c) => (
            <tr key={c.claim_id} tabIndex={0} onClick={() => onOpen(c.claim_id)}
                onKeyDown={(e) => e.key === 'Enter' && onOpen(c.claim_id)}>
              <td><strong>{c.claim_id}</strong></td><td>{c.customer}</td><td>{c.claim_type}</td>
              <td className="num">{rupees(c.amount_claimed_inr)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </>
  );
}
