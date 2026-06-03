import React from 'react';
import './ide.css';

/**
 * Ide Page — A premium dark-themed placeholder displaying 'buildingsoom'.
 * Uses css classes imported from ide.css.
 */
function Ide() {
  return (
    <div className="ide-container">
      {/* Ambient glowing orb */}
      <div className="ide-glow-orb" />

      {/* Main card/text content container */}
      <div className="ide-content">
        {/* Styled Logo / Brand Mark */}
        <div className="ide-logo">
          S
        </div>

        {/* Center Main Text */}
        <h1 className="ide-title">
          buildingsoom
        </h1>
        
        {/* Tech Badge / Subtext */}
        <p className="ide-badge">
          Shopify Liquid IDE v2.0
        </p>
      </div>
    </div>
  );
}

export default Ide;
