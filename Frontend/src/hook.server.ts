import type { Handle } from '@sveltejs/kit';

export const handle: Handle = async ({ event, resolve }) => {
  const token = event.cookies.get('access_token');

  if (token) {
    event.fetch = ((fetch) => {
      return (input, init = {}) => {
        init.headers = {
          ...init.headers,
          Authorization: `Bearer ${token}`
        };
        return fetch(input, init);
      };
    })(event.fetch);
  }

  return resolve(event);
};
