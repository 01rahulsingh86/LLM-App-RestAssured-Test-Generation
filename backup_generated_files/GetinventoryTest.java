package com.example.api.tests;

import io.restassured.RestAssured;
import io.restassured.http.ContentType;
import org.testng.annotations.Test;
import static io.restassured.RestAssured.*;
import static org.hamcrest.Matchers.*;

/**
 * Generated test class for GET /store/inventory
 * Based on Swagger/OpenAPI specification
 */
public class GetinventoryTest extends BaseApiTest {
    
    private TestDataFactory testDataFactory = new TestDataFactory();
    
    @Test
    public void testGetinventorySuccess() {
        given()
        .when()
            .get("/store/inventory")
        .then()
            .statusCode(anyOf(equalTo(200)));
    }

    @Test
    public void testGetinventoryMethodNotAllowed() {
        given()
        .when()
            .post("/store/inventory")
        .then()
            .statusCode(405);
    }
}
