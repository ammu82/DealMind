import axios from "axios";

const API = axios.create({
  baseURL: "http://127.0.0.1:8000",
  headers: {
    "Content-Type": "application/json",
  },
});

export const getDeals = async () => {
  const response = await API.get("/deals");
  return response.data;
};

export default API;

