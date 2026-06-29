package com.prepaidmanager.utils;

import android.content.Context;
import android.content.SharedPreferences;

public class PrefsManager {
    private SharedPreferences prefs;
    private static final String PREF_NAME = "prepaid_prefs";
    private static final String KEY_ACCOUNT = "account_number";
    private static final String KEY_PROVIDER = "provider";
    private static final String KEY_SERVER = "server_url";

    public PrefsManager(Context context) {
        prefs = context.getSharedPreferences(PREF_NAME, Context.MODE_PRIVATE);
    }

    public void saveLogin(String account, String provider) {
        prefs.edit()
                .putString(KEY_ACCOUNT, account)
                .putString(KEY_PROVIDER, provider)
                .putBoolean("logged_in", true)
                .apply();
    }

    public boolean isLoggedIn() {
        return prefs.getBoolean("logged_in", false);
    }

    public String getAccountNumber() {
        return prefs.getString(KEY_ACCOUNT, "");
    }

    public String getProvider() {
        return prefs.getString(KEY_PROVIDER, "nesco");
    }

    public void saveServerUrl(String url) {
        prefs.edit().putString(KEY_SERVER, url).apply();
    }

    public String getServerUrl() {
        return prefs.getString(KEY_SERVER, "http://127.0.0.1:8000");
    }

    public void clearLogin() {
        prefs.edit().clear().apply();
    }
}
