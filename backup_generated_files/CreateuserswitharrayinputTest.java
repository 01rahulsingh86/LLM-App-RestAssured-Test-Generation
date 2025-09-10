package com.example.api.tests;

import io.restassured.RestAssured;
import io.restassured.http.ContentType;
import org.testng.annotations.Test;
import static io.restassured.RestAssured.*;
import static org.hamcrest.Matchers.*;

/**
 * Generated test class for POST /user/createWithArray
 * Based on Swagger/OpenAPI specification
 */
public class CreateuserswitharrayinputTest extends BaseApiTest {
    
    private TestDataFactory testDataFactory = new TestDataFactory();
    
    @Test
    public void testCreateuserswitharrayinputSuccess() {
        given()
            .contentType(ContentType.JSON)
            .body("{}")
        .when()
            .post("/user/createWithArray")
        .then()
            .statusCode(anyOf(equalTo(200)));
    }

    @Test
    public void testCreateuserswitharrayinputMethodNotAllowed() {
        given()
        .when()
            .get("/user/createWithArray")
        .then()
            .statusCode(405);
    }
}
