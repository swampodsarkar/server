package com.prepaidmanager.api;

import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.net.HttpURLConnection;
import java.net.URL;
import org.json.JSONObject;

public class NescoClient {
    private static final String BASE_URL = "http://127.0.0.1:8000/api/nesco";

    public static String fetch(String command, String customer) throws Exception {
        URL url = new URL(BASE_URL + "/" + command + "?customer=" + customer);
        HttpURLConnection conn = (HttpURLConnection) url.openConnection();
        conn.setConnectTimeout(15000);
        conn.setReadTimeout(15000);

        BufferedReader reader = new BufferedReader(new InputStreamReader(conn.getInputStream()));
        StringBuilder sb = new StringBuilder();
        String line;
        while ((line = reader.readLine()) != null) sb.append(line);
        reader.close();
        return sb.toString();
    }

    public static double getBalance(String customer) throws Exception {
        String json = fetch("balance", customer);
        return new JSONObject(json).optDouble("data", 0);
    }
}
