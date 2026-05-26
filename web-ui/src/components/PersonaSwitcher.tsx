import { useState } from 'react';
import { useAuth } from '../contexts/AuthContext';
import { updateUserPersona } from '../services/authService';
import './personaSwitcher.css';

type Persona = 'persona_a' | 'persona_b' | 'persona_c';

interface PersonaOption {
  id: Persona;
  name: string;
  description: string;
}

const PERSONAS: PersonaOption[] = [
  { id: 'persona_a', name: 'Alice', description: 'Persona A - 100 records' },
  { id: 'persona_b', name: 'Bob', description: 'Persona B - 100 records' },
  { id: 'persona_c', name: 'Charlie', description: 'Persona C - 100 records with PII' },
];

export default function PersonaSwitcher() {
  const { user, refreshUser } = useAuth();
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');
  const [successMessage, setSuccessMessage] = useState('');

  // Get current persona from user attributes (default to persona_a)
  const currentPersona: Persona = (user?.persona as Persona) || 'persona_a';

  const handlePersonaSwitch = async (newPersona: Persona) => {
    if (newPersona === currentPersona) {
      return; // Already on this persona
    }

    setError('');
    setSuccessMessage('');
    setIsLoading(true);

    try {
      // Update user persona attribute in Cognito
      await updateUserPersona(newPersona);

      // Re-authenticate to get new JWT tokens with updated persona
      await refreshUser();

      setSuccessMessage(`Successfully switched to ${PERSONAS.find(p => p.id === newPersona)?.name}`);
      
      // Clear success message after 3 seconds
      setTimeout(() => setSuccessMessage(''), 3000);
    } catch (err: any) {
      console.error('Persona switch error:', err);
      setError(err.message || 'Failed to switch persona. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="persona-switcher">
      <div className="persona-switcher-header">
        <h3>User Persona</h3>
        <span className="current-persona-badge">
          {PERSONAS.find(p => p.id === currentPersona)?.name || 'Unknown'}
        </span>
      </div>

      <div className="persona-options">
        {PERSONAS.map((persona) => (
          <button
            key={persona.id}
            className={`persona-option ${currentPersona === persona.id ? 'active' : ''}`}
            onClick={() => handlePersonaSwitch(persona.id)}
            disabled={isLoading || currentPersona === persona.id}
          >
            <div className="persona-name">{persona.name}</div>
            <div className="persona-description">{persona.description}</div>
          </button>
        ))}
      </div>

      {error && <div className="error-message">{error}</div>}
      {successMessage && <div className="success-message">{successMessage}</div>}
      {isLoading && <div className="loading-indicator">Switching persona...</div>}
    </div>
  );
}
