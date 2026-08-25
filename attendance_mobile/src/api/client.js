//import axios from "axios";
//import AsyncStorage from "@react-native-async-storage/async-storage";
//
//// Using localhost because traffic is routed via `adb reverse` over USB
//const API_BASE_URL = 'http://10.107.34.217:8000/api';
//
//const client = axios.create({ baseURL: API_BASE_URL });
//
//client.interceptors.request.use(async (config) => {
//  const token = await AsyncStorage.getItem("access_token");
//  if (token) config.headers.Authorization = `Bearer ${token}`;
//  return config;
//});
//
//export default client;




    import axios from "axios";
    import AsyncStorage from "@react-native-async-storage/async-storage";

    const API_BASE_URL = "http://10.29.227.217:8000/api";

    const client = axios.create({
      baseURL: API_BASE_URL,
      timeout: 10000,
    });

    client.interceptors.request.use(async (config) => {
      const token = await AsyncStorage.getItem("access_token");

      if (token) {
        config.headers.Authorization = "Bearer " + token;
      }

      return config;
    });

    export default client;


