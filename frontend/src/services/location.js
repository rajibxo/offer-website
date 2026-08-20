let googleMapsPromise;

export function getBrowserLocation() {
  return new Promise((resolve, reject) => {
    if (!navigator.geolocation) {
      reject(new Error("Browser location is unavailable."));
      return;
    }

    navigator.geolocation.getCurrentPosition(
      ({ coords }) => resolve({ latitude: coords.latitude, longitude: coords.longitude }),
      reject,
      { enableHighAccuracy: false, timeout: 8000, maximumAge: 300000 },
    );
  });
}

function loadGoogleMaps() {
  const apiKey = import.meta.env.VITE_GOOGLE_MAPS_API_KEY?.trim();

  if (!apiKey) {
    return Promise.reject(new Error("Google Maps API key is not configured."));
  }

  if (window.google?.maps?.importLibrary) {
    return Promise.resolve(window.google.maps);
  }

  if (!googleMapsPromise) {
    googleMapsPromise = new Promise((resolve, reject) => {
      const callbackName = `offerkiGoogleMapsReady${Date.now()}`;
      const script = document.createElement("script");

      window[callbackName] = () => {
        delete window[callbackName];
        resolve(window.google.maps);
      };

      script.src = `https://maps.googleapis.com/maps/api/js?key=${encodeURIComponent(apiKey)}&loading=async&callback=${callbackName}`;
      script.async = true;
      script.onerror = () => {
        delete window[callbackName];
        googleMapsPromise = null;
        reject(new Error("Google Maps could not be loaded."));
      };
      document.head.appendChild(script);
    });
  }

  return googleMapsPromise;
}

export async function reverseGeocodeWithGoogle(latitude, longitude) {
  const maps = await loadGoogleMaps();
  const { Geocoder } = await maps.importLibrary("geocoding");
  const geocoder = new Geocoder();
  const { results } = await geocoder.geocode({ location: { lat: latitude, lng: longitude } });

  if (!results.length) {
    throw new Error("No location name was found.");
  }

  const components = results[0].address_components || [];
  const findComponent = (...types) => components.find((component) => types.some((type) => component.types.includes(type)))?.long_name;
  const locality = findComponent("locality", "postal_town", "administrative_area_level_2", "administrative_area_level_1");
  const country = findComponent("country");

  return [locality, country].filter(Boolean).join(", ") || results[0].formatted_address;
}
