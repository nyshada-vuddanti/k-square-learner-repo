import React, { useState } from 'react';
import { CLAIMS, Claim } from './data/claims';
import ClaimsInbox from './components/ClaimsInbox';
import AiSummary from './components/AiSummary';
import Decision from './components/Decision';

type Screen = 'inbox' | 'summary' | 'decision';

// Version 1: a rough prototype, made quickly to show to Sunita.
// It is NOT finished on purpose. Watching her use it tells us what is wrong.
export default function App() {
  // What the app remembers (its state)
  const [claims, setClaims] = useState<Claim[]>(CLAIMS);
  const [screen, setScreen] = useState<Screen>('inbox');
  const [openId, setOpenId] = useState<string | null>(null);
  const claim = claims.find((c) => c.claim_id === openId);

  const open = (id: string) => {
    setOpenId(id);
    setScreen('summary');
  };

  // A button was clicked: only the open claim gets its new status
  const decide = (status: string) => {
    setClaims(claims.map((c) => (c.claim_id === openId ? { ...c, status } : c)));
  };

  return (
    <>
      <div className="banner">Prototype, version 1: made-up claims, nothing is saved</div>
      <main>
        {screen === 'inbox' && <ClaimsInbox claims={claims} onOpen={open} />}
        {screen === 'summary' && claim && (
          <AiSummary claim={claim} onBack={() => setScreen('inbox')} onNext={() => setScreen('decision')} />
        )}
        {screen === 'decision' && claim && (
          <Decision claim={claim} onBack={() => setScreen('summary')} onDecide={decide} />
        )}
      </main>
    </>
  );
}
