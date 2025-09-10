package com.example.api.tests;

import io.restassured.RestAssured;
import io.restassured.http.ContentType;
import org.testng.annotations.Test;
import static io.restassured.RestAssured.*;
import static org.hamcrest.Matchers.*;

/**
 * Generated test class for POST /user/createWithList
 * Based on Swagger/OpenAPI specification
 */
public class CreateuserswithlistinputTest extends BaseApiTest {
    
    private TestDataFactory testDataFactory = new TestDataFactory();
    
    @Test
    public void testCreateuserswithlistinputSuccess() {
        given()
            .contentType(ContentType.JSON)
            .body("{}")
        .when()
            .post("/user/createWithList")
        .then()
            .statusCode(anyOf(equalTo(200)));
    }

    @Test
    public void testCreateuserswithlistinputMethodNotAllowed() {
        given()
        .when()
            .get("/user/createWithList")
        .then()
            .statusCode(405);
    }
}
