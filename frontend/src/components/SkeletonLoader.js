/**
 * Composant de chargement skeleton pour meilleure UX
 */
import React from 'react';
import './SkeletonLoader.css';

const SkeletonLoader = ({ type = 'card', count = 1 }) => {
  const items = Array.from({ length: count }, (_, i) => i);

  if (type === 'card') {
    return (
      <>
        {items.map((i) => (
          <div key={i} className="skeleton-card">
            <div className="skeleton-line skeleton-title"></div>
            <div className="skeleton-line skeleton-text"></div>
            <div className="skeleton-line skeleton-text short"></div>
          </div>
        ))}
      </>
    );
  }

  if (type === 'message') {
    return (
      <div className="skeleton-message">
        <div className="skeleton-avatar"></div>
        <div className="skeleton-content">
          <div className="skeleton-line"></div>
          <div className="skeleton-line short"></div>
        </div>
      </div>
    );
  }

  if (type === 'list') {
    return (
      <>
        {items.map((i) => (
          <div key={i} className="skeleton-list-item">
            <div className="skeleton-line"></div>
          </div>
        ))}
      </>
    );
  }

  return null;
};

export default React.memo(SkeletonLoader);

