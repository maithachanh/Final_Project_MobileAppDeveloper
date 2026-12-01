const staticConfig = require('./app.json').expo;

module.exports = ({ config = {} }) => {
  const googleMapsApiKey = process.env.GOOGLE_MAPS_API_KEY;
  const android = {
    ...staticConfig.android,
    ...config.android,
  };

  if (googleMapsApiKey) {
    android.config = {
      ...staticConfig.android?.config,
      ...config.android?.config,
      googleMaps: {
        ...staticConfig.android?.config?.googleMaps,
        ...config.android?.config?.googleMaps,
        apiKey: googleMapsApiKey,
      },
    };
  }

  return {
    ...staticConfig,
    ...config,
    android,
  };
};
