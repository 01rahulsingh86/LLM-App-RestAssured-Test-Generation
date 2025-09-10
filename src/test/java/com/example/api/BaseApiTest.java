package com.example.api;

import io.restassured.RestAssured;
import io.restassured.builder.RequestSpecBuilder;
import io.restassured.config.HttpClientConfig;
import io.restassured.config.RestAssuredConfig;
import io.restassured.http.ContentType;
import io.restassured.response.Response;
import io.restassured.specification.RequestSpecification;
import org.testng.annotations.BeforeSuite;
import org.testng.annotations.AfterSuite;

import java.util.ArrayList;
import java.util.List;

public class BaseApiTest {

    protected static String baseUrl;
    protected static String apiToken;

    private static final List<Object> resourcesForCleanup = new ArrayList<>();

    @BeforeSuite(alwaysRun = true)
    public void setUpSuite() {
        // Read from system properties or env; fall back to petstore
        baseUrl  = System.getProperty("baseUrl", System.getenv("BASE_URL"));
        if (baseUrl == null || baseUrl.isEmpty()) {
            baseUrl = "https://petstore.swagger.io/v2";
        }
        apiToken = System.getProperty("apiToken", System.getenv("API_TOKEN"));

        // Global request spec (RestAssured 5.x way)
        RestAssured.requestSpecification = new RequestSpecBuilder()
                .setBaseUri(baseUrl)
                .setContentType(ContentType.JSON)
                .build();

        // Timeouts
        RestAssured.config = RestAssuredConfig.config().httpClient(
                HttpClientConfig.httpClientConfig()
                        .setParam("http.socket.timeout", 30000)
                        .setParam("http.connection.timeout", 30000)
        );
    }

    /** Auth-aware given() */
    protected RequestSpecification givenAuth() {
        RequestSpecification spec = RestAssured.given();
        if (apiToken != null && !apiToken.isEmpty()) {
            spec.auth().oauth2(apiToken);
        }
        return spec;
    }

    // Convenience helpers the tests can call (correct RA signatures)
    protected Response get(String path) {
        return givenAuth().when().get(path);
    }

    protected Response delete(String path) {
        return givenAuth().when().delete(path);
    }

    protected Response post(String path, Object body) {
        return givenAuth().body(body).when().post(path);
    }

    protected Response put(String path, Object body) {
        return givenAuth().body(body).when().put(path);
    }

    protected void addResourceForCleanup(Object resource) {
        resourcesForCleanup.add(resource);
    }

    @AfterSuite(alwaysRun = true)
    public void tearDownSuite() {
        // Iterate resourcesForCleanup and delete if your API supports it
        // (left empty for now)
    }
}
