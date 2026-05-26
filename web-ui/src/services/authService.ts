import {
  CognitoUserPool,
  CognitoUser,
  AuthenticationDetails,
  CognitoUserAttribute,
  ISignUpResult,
} from 'amazon-cognito-identity-js';

const poolData = {
  UserPoolId: import.meta.env.VITE_USER_POOL_ID || 'us-east-1_LOCALTEST',
  ClientId: import.meta.env.VITE_CLIENT_ID || 'local-test-client-id',
};

// Only initialize Cognito if we have real credentials
const hasRealCredentials = 
  import.meta.env.VITE_USER_POOL_ID && 
  import.meta.env.VITE_USER_POOL_ID !== 'us-east-1_LOCALTEST';

const userPool = hasRealCredentials ? new CognitoUserPool(poolData) : null;

export interface SignUpParams {
  email: string;
  password: string;
  name?: string;
}

export interface SignInParams {
  email: string;
  password: string;
}

export interface AuthTokens {
  idToken: string;
  accessToken: string;
  refreshToken: string;
}

export interface AuthenticatedUser {
  username: string;
  email: string;
  tokens: AuthTokens;
  persona?: string;
}

/**
 * Sign up a new user with email and password
 */
export const signUp = (params: SignUpParams): Promise<ISignUpResult> => {
  return new Promise((resolve, reject) => {
    if (!userPool) {
      reject(new Error('Cognito not configured. Set VITE_USER_POOL_ID and VITE_CLIENT_ID in .env'));
      return;
    }

    const { email, password, name } = params;

    const attributeList: CognitoUserAttribute[] = [
      new CognitoUserAttribute({
        Name: 'email',
        Value: email,
      }),
    ];

    if (name) {
      attributeList.push(
        new CognitoUserAttribute({
          Name: 'name',
          Value: name,
        })
      );
    }

    userPool.signUp(email, password, attributeList, [], (err, result) => {
      if (err) {
        reject(err);
        return;
      }
      resolve(result!);
    });
  });
};

/**
 * Confirm sign up with verification code
 */
export const confirmSignUp = (email: string, code: string): Promise<void> => {
  return new Promise((resolve, reject) => {
    if (!userPool) {
      reject(new Error('Cognito not configured'));
      return;
    }

    const cognitoUser = new CognitoUser({
      Username: email,
      Pool: userPool,
    });

    cognitoUser.confirmRegistration(code, true, (err) => {
      if (err) {
        reject(err);
        return;
      }
      resolve();
    });
  });
};

/**
 * Sign in with email and password
 */
export const signIn = (params: SignInParams): Promise<AuthenticatedUser> => {
  return new Promise((resolve, reject) => {
    if (!userPool) {
      reject(new Error('Cognito not configured. Set VITE_USER_POOL_ID and VITE_CLIENT_ID in .env'));
      return;
    }

    const { email, password } = params;

    const authenticationDetails = new AuthenticationDetails({
      Username: email,
      Password: password,
    });

    const cognitoUser = new CognitoUser({
      Username: email,
      Pool: userPool,
    });

    cognitoUser.authenticateUser(authenticationDetails, {
      onSuccess: (result) => {
        const tokens: AuthTokens = {
          idToken: result.getIdToken().getJwtToken(),
          accessToken: result.getAccessToken().getJwtToken(),
          refreshToken: result.getRefreshToken().getToken(),
        };

        const user: AuthenticatedUser = {
          username: email,
          email: email,
          tokens,
        };

        // Store tokens in localStorage
        localStorage.setItem('authTokens', JSON.stringify(tokens));
        localStorage.setItem('userEmail', email);

        resolve(user);
      },
      onFailure: (err) => {
        reject(err);
      },
    });
  });
};

/**
 * Sign out the current user
 */
export const signOut = (): Promise<void> => {
  return new Promise((resolve) => {
    if (userPool) {
      const cognitoUser = userPool.getCurrentUser();
      if (cognitoUser) {
        cognitoUser.signOut();
      }
    }

    // Clear tokens from localStorage
    localStorage.removeItem('authTokens');
    localStorage.removeItem('userEmail');

    resolve();
  });
};

/**
 * Get current authenticated user
 */
export const getCurrentUser = (): Promise<AuthenticatedUser | null> => {
  return new Promise((resolve, reject) => {
    if (!userPool) {
      resolve(null);
      return;
    }

    const cognitoUser = userPool.getCurrentUser();

    if (!cognitoUser) {
      resolve(null);
      return;
    }

    cognitoUser.getSession((err: Error | null, session: any) => {
      if (err) {
        reject(err);
        return;
      }

      if (!session.isValid()) {
        resolve(null);
        return;
      }

      const tokens: AuthTokens = {
        idToken: session.getIdToken().getJwtToken(),
        accessToken: session.getAccessToken().getJwtToken(),
        refreshToken: session.getRefreshToken().getToken(),
      };

      cognitoUser.getUserAttributes((err, attributes) => {
        if (err) {
          reject(err);
          return;
        }

        const emailAttr = attributes?.find((attr) => attr.Name === 'email');
        const email = emailAttr?.Value || cognitoUser.getUsername();

        const personaAttr = attributes?.find((attr) => attr.Name === 'custom:user_persona');
        const persona = personaAttr?.Value;

        const user: AuthenticatedUser = {
          username: cognitoUser.getUsername(),
          email,
          tokens,
          persona,
        };

        resolve(user);
      });
    });
  });
};

/**
 * Resend verification code
 */
export const resendConfirmationCode = (email: string): Promise<void> => {
  return new Promise((resolve, reject) => {
    if (!userPool) {
      reject(new Error('Cognito not configured'));
      return;
    }

    const cognitoUser = new CognitoUser({
      Username: email,
      Pool: userPool,
    });

    cognitoUser.resendConfirmationCode((err) => {
      if (err) {
        reject(err);
        return;
      }
      resolve();
    });
  });
};

/**
 * Update user persona custom attribute
 */
export const updateUserPersona = (persona: string): Promise<void> => {
  return new Promise((resolve, reject) => {
    if (!userPool) {
      reject(new Error('Cognito not configured'));
      return;
    }

    const cognitoUser = userPool.getCurrentUser();

    if (!cognitoUser) {
      reject(new Error('No authenticated user'));
      return;
    }

    cognitoUser.getSession((err: Error | null, session: any) => {
      if (err) {
        reject(err);
        return;
      }

      if (!session.isValid()) {
        reject(new Error('Session is not valid'));
        return;
      }

      const attributeList = [
        new CognitoUserAttribute({
          Name: 'custom:user_persona',
          Value: persona,
        }),
      ];

      cognitoUser.updateAttributes(attributeList, (err) => {
        if (err) {
          reject(err);
          return;
        }
        resolve();
      });
    });
  });
};
